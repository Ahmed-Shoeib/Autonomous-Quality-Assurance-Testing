"""Bounded OpenAPI response contracts and value-free evidence."""
from dataclasses import dataclass
import json
import re

from .evaluators import EvidenceUnavailable

KINDS = {type(None): "null", bool: "boolean", int: "integer", float: "number",
         str: "string", dict: "object", list: "array"}
ANNOTATIONS = {"title", "description", "example", "examples", "deprecated", "$comment"}
MEDIA_TYPE = re.compile(r"[a-z0-9!#$&^_.+-]+/[a-z0-9!#$&^_.+-]+")


class ApiEvidenceUnavailable(EvidenceUnavailable):
    def __init__(self, code, **details):
        super().__init__(code)
        self.details = {"code": code, **details}


def invalid_constant(_):
    raise ValueError("Invalid JSON constant")


@dataclass(frozen=True)
class HttpObservation:
    status: int
    media_type: str | None
    body_state: str
    body: object = None
    etag: str | None = None

    @classmethod
    def from_bytes(cls, status, content_type, raw, etag):
        media = content_type.partition(";")[0].strip().lower()
        media = media if MEDIA_TYPE.fullmatch(media) else None
        if raw is None:
            return cls(status, media, "not_read", etag=etag)
        if not raw:
            return cls(status, media, "empty", etag=etag)
        try:
            return cls(status, media, "json", json.loads(raw, parse_constant=invalid_constant), etag)
        except (ValueError, UnicodeError, RecursionError):
            return cls(status, media, "malformed_json", etag=etag)

    def metadata(self):
        return {"status": self.status, "media_type": self.media_type, "body_state": self.body_state}


def documented_response(document, check):
    try:
        version = document["openapi"]
        if not isinstance(version, str) or not re.fullmatch(r"3\.[01]\.\d+", version):
            raise ApiEvidenceUnavailable("unsupported_openapi_version")
        responses = document["paths"][check.path]["get"]["responses"]
    except (KeyError, TypeError) as exc:
        raise ApiEvidenceUnavailable("undocumented_response") from exc
    try:
        response = responses[str(check.status)]
        if not isinstance(response, dict) or "$ref" in response:
            raise ApiEvidenceUnavailable("unsupported_openapi_response")
        content = response.get("content", {})
        if not isinstance(content, dict):
            raise ApiEvidenceUnavailable("unsupported_openapi_response")
        media = check.response_contract.media_type
        if media is None:
            if content:
                raise ApiEvidenceUnavailable("undocumented_empty_response")
            return {"schema": None}
        return {"schema": normalize_schema(content[media]["schema"], document)}
    except (KeyError, TypeError) as exc:
        raise ApiEvidenceUnavailable("undocumented_media_or_schema") from exc


def normalize_schema(root, document):
    remaining = 256

    def visit(schema, depth=0, refs=()):
        nonlocal remaining
        remaining -= 1
        if depth > 12 or remaining < 0:
            raise ApiEvidenceUnavailable("schema_limits_exceeded")
        if not isinstance(schema, dict):
            raise ApiEvidenceUnavailable("unsupported_schema_shape")
        if "$ref" in schema:
            ref = schema["$ref"]
            if (not isinstance(ref, str) or not ref.startswith("#/components/schemas/") or ref in refs
                    or schema.keys() - ANNOTATIONS - {"$ref"}):
                raise ApiEvidenceUnavailable("unsupported_schema_reference")
            target = document
            try:
                for part in ref[2:].split("/"):
                    target = target[part.replace("~1", "/").replace("~0", "~")]
            except (KeyError, TypeError) as exc:
                raise ApiEvidenceUnavailable("unresolved_schema_reference") from exc
            return visit(target, depth + 1, (*refs, ref))
        kind = schema.get("type")
        if kind not in tuple(KINDS.values()):
            raise ApiEvidenceUnavailable("unsupported_schema_type")
        keys = {"type"}
        normalized = {"type": kind}
        if kind == "object":
            keys |= {"properties", "required", "additionalProperties"}
            properties = schema.get("properties", {})
            required = schema.get("required", [])
            additional = schema.get("additionalProperties", True)
            if (not isinstance(properties, dict) or not isinstance(required, list)
                    or any(not isinstance(key, str) for key in required)
                    or len(set(required)) != len(required) or not set(required) <= properties.keys()
                    or type(additional) is not bool):
                raise ApiEvidenceUnavailable("unsupported_object_schema")
            normalized.update(properties=[[key, visit(value, depth + 1, refs)] for key, value in properties.items()],
                              required=required, additionalProperties=additional)
        elif kind == "array":
            keys.add("items")
            normalized["items"] = visit(schema.get("items"), depth + 1, refs)
        unsupported = sorted(schema.keys() - keys - ANNOTATIONS)
        if unsupported:
            raise ApiEvidenceUnavailable("unsupported_schema_keyword", keywords=unsupported[:8])
        return normalized

    return visit(root)


def project_shape(value, schema):
    remaining = 2048

    def visit(item, spec):
        nonlocal remaining
        remaining -= 1
        if remaining < 0:
            raise ApiEvidenceUnavailable("response_shape_limits_exceeded")
        kind = KINDS[type(item)]
        if spec["type"] == "integer" and type(item) is float and item.is_integer():
            kind = "integer"
        result = {"type": kind}
        if kind == spec["type"] == "object":
            properties = dict(spec["properties"])
            result["properties"] = [[key, visit(item[key], child)] for key, child in properties.items() if key in item]
            result["extra_count"] = len(item.keys() - properties.keys())
        elif kind == spec["type"] == "array":
            result["items"] = [visit(child, spec["items"]) for child in item]
        return result

    return visit(value, schema)


def first_shape_violation(shape, schema, path=()):
    kind, expected = shape["type"], schema["type"]
    if kind not in KINDS.values():
        raise ValueError("Invalid recorded JSON type")
    if kind != expected and (expected, kind) != ("number", "integer"):
        return {"code": "wrong_type", "path": list(path), "expected_type": expected, "observed_type": kind}
    if expected == "object":
        fields = dict(shape["properties"])
        properties = dict(schema["properties"])
        for key in schema["required"]:
            if key not in fields:
                return {"code": "missing_required_field", "path": [*path, key]}
        if not schema["additionalProperties"] and shape["extra_count"]:
            return {"code": "unexpected_fields", "path": list(path)}
        children = ((key, value, properties[key]) for key, value in fields.items())
    elif expected == "array":
        children = ((index, value, schema["items"]) for index, value in enumerate(shape["items"]))
    else:
        return None
    for key, child, spec in children:
        violation = first_shape_violation(child, spec, (*path, key))
        if violation:
            return violation
    return None


def response_violation(check, observed):
    if observed["status"] != check.status:
        return {"code": "unexpected_status"}
    if check.response_contract is None:
        return None
    media = check.response_contract.media_type
    state = observed["body_state"]
    if state not in {"empty", "json", "malformed_json"}:
        raise ValueError("Missing body evidence")
    if media is None:
        return None if state == "empty" else {"code": "unexpected_response_body"}
    if observed["media_type"] != media:
        return {"code": "unexpected_media_type"}
    if state != "json":
        return {"code": "empty_json_body" if state == "empty" else "malformed_json"}
    return first_shape_violation(observed["shape"], observed["documented"]["schema"])
