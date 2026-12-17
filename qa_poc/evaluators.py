"""Shared deterministic evidence evaluation."""
from urllib.parse import urlsplit

from .contracts import EvidenceRecord
from .schemas import now


class EvidenceUnavailable(ValueError):
    pass


def value_at(data, path):
    for part in path:
        if isinstance(part, str) and isinstance(data, dict) and part in data:
            data = data[part]
        elif type(part) is int and isinstance(data, list) and 0 <= part < len(data):
            data = data[part]
        else:
            raise EvidenceUnavailable("Configured evidence path is missing")
    return data


def matches(expected, actual, comparator):
    if comparator == "contains":
        return isinstance(expected, str) and isinstance(actual, str) and expected in actual
    if type(expected) is not type(actual):
        return False
    if isinstance(expected, list):
        return len(expected) == len(actual) and all(matches(a, b, "equals") for a, b in zip(expected, actual))
    if isinstance(expected, dict):
        return expected.keys() == actual.keys() and all(matches(v, actual[k], "equals") for k, v in expected.items())
    return expected == actual


def observation_ready(step, data):
    if step.gate is None:
        return True
    gate = step.gate
    value = urlsplit(data["url"]).path if gate.field == "path" else data[gate.field]
    return bool(value.strip()) if gate.match == "nonempty" else matches(gate.value, value, gate.match)


def save_evidence(board, store, category, action_id, payload):
    ref = store.write(f"{category}/{action_id}.json", payload)
    board.evidence.append(EvidenceRecord(action_id=action_id, kind=category,
                                         artifact=ref, captured_at=now()))
    return ref
