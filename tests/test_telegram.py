import json

import httpx
import pytest

from qa_poc import report_delivery, telegram


@pytest.mark.parametrize("status", [200, 403])
def test_telegram_sends_the_pdf_once_and_records_provider_outcome(tmp_path, monkeypatch, status):
    folder = tmp_path / "run_123456abcdef"
    folder.mkdir()
    control = tmp_path / "control"
    control.mkdir()
    (control / "control.json").write_text('{"project_name":"QA fixture"}')
    (folder / "report.json").write_text('{"assertions":[]}')
    (folder / "report.pdf").write_bytes(b"%PDF-fixture")
    settings = telegram.TelegramSettings(_env_file=None, bot_token="12345:fixtureToken", chat_id="123456")
    requests = []
    real_client = httpx.Client

    def bot(request):
        requests.append(request)
        assert request.url.path.endswith("/sendDocument")
        assert b'filename="qa-report-run_123456abcdef.pdf"' in request.content
        assert b"application/pdf" in request.content and b"%PDF-fixture" in request.content
        assert b'name="chat_id"' in request.content and b"123456" in request.content
        return httpx.Response(status, json={"ok": status == 200, "result": {"message_id": 1}})

    monkeypatch.setenv("QA_REPORT_CHANNEL", "telegram")
    monkeypatch.setattr(telegram, "TelegramSettings", lambda: settings)
    monkeypatch.setattr(telegram.httpx, "Client",
                        lambda **kwargs: real_client(transport=httpx.MockTransport(bot), **kwargs))
    report_delivery.deliver_report(control, folder, tmp_path)
    report_delivery.deliver_report(control, folder, tmp_path)
    assert len(requests) == 1
    record = (control / "report_delivery.json").read_text()
    assert "fixtureToken" not in record and "123456" not in record
    assert json.loads(record) == ({"status": "ACCEPTED", "channel": "telegram"} if status == 200 else
                                  {"status": "FAILED", "channel": "telegram", "stage": "telegram", "http_status": 403})


def test_pairing_lists_only_private_chat_ids(monkeypatch):
    settings = telegram.TelegramSettings(_env_file=None, bot_token="12345:fixtureToken")
    real_client = httpx.Client

    def bot(request):
        assert request.url.path.endswith("/getUpdates")
        return httpx.Response(200, json={"result": [{"message": {"chat": {"id": 42, "type": "private"}}},
            {"message": {"chat": {"id": -99, "type": "group"}}}]})

    monkeypatch.setattr(telegram.httpx, "Client",
                        lambda **kwargs: real_client(transport=httpx.MockTransport(bot), **kwargs))
    assert telegram.private_chat_ids(settings) == [42]
