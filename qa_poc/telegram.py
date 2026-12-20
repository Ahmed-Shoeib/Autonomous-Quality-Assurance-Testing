"""Telegram Bot API transport for client reports and private-chat setup."""
import re

import httpx
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class TelegramSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="QA_TELEGRAM_", env_file=".env", extra="ignore",
                                      hide_input_in_errors=True)

    bot_token: SecretStr = SecretStr("")
    chat_id: str = ""

    @property
    def has_token(self):
        return bool(re.fullmatch(r"[0-9]+:[A-Za-z0-9_-]+", self.bot_token.get_secret_value()))

    @property
    def ready(self):
        return self.has_token and bool(re.fullmatch(r"[1-9][0-9]{0,19}", self.chat_id))

    def client(self):
        return httpx.Client(base_url=f"https://api.telegram.org/bot{self.bot_token.get_secret_value()}/",
                            timeout=20, follow_redirects=False, trust_env=False)


def send_pdf(settings, pdf, filename):
    with settings.client() as client:
        response = client.post("sendDocument", data={"chat_id": settings.chat_id, "caption": "Your QA test report is ready."},
                               files={"document": (filename, pdf, "application/pdf")})
        response.raise_for_status()
        data = response.json()
        if not data.get("ok") or "message_id" not in data.get("result", {}):
            raise ValueError("Telegram did not confirm the document request")


def private_chat_ids(settings):
    if not settings.has_token:
        raise ValueError("Set QA_TELEGRAM_BOT_TOKEN in your local .env first.")
    try:
        with settings.client() as client:
            response = client.get("getUpdates", params={"timeout": 0})
            response.raise_for_status()
            updates = response.json()["result"]
    except (httpx.HTTPError, KeyError, ValueError):
        raise ValueError("Could not read bot updates. Check the bot token and use a dedicated bot without a webhook.") from None
    chats = [entry.get("message", {}).get("chat", {}) for entry in updates]
    return sorted({chat["id"] for chat in chats if chat.get("type") == "private" and isinstance(chat.get("id"), int)})


def main():
    try:
        chat_ids = private_chat_ids(TelegramSettings())
    except ValueError as error:
        raise SystemExit(str(error)) from None
    if not chat_ids:
        raise SystemExit("No private chat found. Open your bot in Telegram, press Start or send it a message, then retry.")
    for chat_id in chat_ids:
        print(chat_id)


if __name__ == "__main__":
    main()
