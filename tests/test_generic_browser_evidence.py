from types import SimpleNamespace
from unittest.mock import Mock

import httpx
import pytest

from qa_poc.browser_actions import FunctionalBrowser
from qa_poc.evaluators import EvidenceUnavailable, browser_value, matches
from qa_poc.workflow_contracts import WorkflowRequest, WorkflowStep


@pytest.mark.parametrize("url,method,kind", [
    ("https://other.example/items", "GET", "fetch"),
    ("https://api.example/items", "POST", "fetch"),
    ("https://api.example/items", "GET", "document"),
])
def test_external_browser_scope_blocks_unapproved_requests(url, method, kind, monkeypatch):
    stream = Mock()
    monkeypatch.setattr("qa_poc.browser_actions.httpx.stream", stream)
    runtime = SimpleNamespace(allowed_origin=("https", "shop.example", 443),
                              browser_read_origins={("https", "api.example", 443)},
                              record_external_read=Mock())
    runtime.route_external_read = lambda route: FunctionalBrowser.route_external_read(runtime, route)
    route = Mock(request=SimpleNamespace(url=url, method=method, resource_type=kind))
    FunctionalBrowser.route_request(runtime, route)
    route.abort.assert_called_once()
    stream.assert_not_called()


def test_approved_external_read_forwards_only_public_headers(monkeypatch):
    def respond(request):
        assert request.headers["origin"] == "https://shop.example"
        assert "authorization" not in request.headers
        assert "cookie" not in request.headers
        return httpx.Response(200, headers={"Access-Control-Allow-Origin": "https://shop.example",
                                            "Set-Cookie": "sample=value"}, json={"items": []})

    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        monkeypatch.setattr("qa_poc.browser_actions.httpx.stream", client.stream)
        runtime = SimpleNamespace(browser_read_origins={("https", "api.example", 443)},
                                  record_external_read=Mock(), timeout=lambda _: 12000, check_stop=Mock())
        route = Mock(request=SimpleNamespace(
            url="https://api.example/items", method="GET", resource_type="xhr",
            headers={"origin": "https://shop.example", "authorization": "test-token", "cookie": "private=value"}))
        FunctionalBrowser.route_external_read(runtime, route)
        route.abort.assert_not_called()
        assert route.fulfill.call_args.kwargs["headers"]["access-control-allow-origin"] == "https://shop.example"
        assert "set-cookie" not in route.fulfill.call_args.kwargs["headers"]


def test_browser_read_origin_requires_bare_https():
    request = {"target": {"url": "https://shop.example"}, "objective": {
        "description": "Verify catalog", "expected_outcomes": ["Catalog is displayed"]}}
    for url in ("http://api.example", "https://api.example/items", "https://shop.example", "https://api.example/?x=1"):
        with pytest.raises(ValueError, match="Browser read dependencies"):
            WorkflowRequest(**request, browser_read_origins=[url])


def test_fragment_comparison_and_incomplete_projection():
    text = "item beta\nbadge\nitem alpha"
    fragments = ["item alpha", "item beta"]
    assert matches(fragments, text, "contains_all")
    assert not matches(fragments, text, "in_order")
    assert matches(fragments[::-1], text, "in_order")
    assert not matches(["item beta", "item beta"], text, "in_order")
    step = WorkflowStep(id="ordered", goal="Check order", expected=fragments, match="in_order", actions=["check"])
    with pytest.raises(EvidenceUnavailable, match="truncated"):
        browser_value(step, {"visible_text": text, "truncated_projections": ["visible_text"]})
