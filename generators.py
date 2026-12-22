from pyrogram import Client as PyroClient
from telethon import TelegramClient
from telethon.sessions import StringSession
from config import API_ID, API_HASH

async def pyro_start(phone: str):
    app = PyroClient(":memory:", api_id=API_ID, api_hash=API_HASH, in_memory=True)
    await app.connect()
    sent = await app.send_code(phone)
    return app, sent.phone_code_hash

async def pyro_finish(app: PyroClient, phone: str, phone_code_hash: str, code: str, password: str | None = None):
    try:
        await app.sign_in(phone, phone_code_hash, code)
    except Exception as e:
        if "SESSION_PASSWORD_NEEDED" in str(e) or "PasswordRequired" in type(e).__name__:
            if not password:
                raise RuntimeError("2FA_REQUIRED")
            await app.check_password(password)
        else:
            raise
    string_session = await app.export_session_string()
    await app.send_message(
        "me",
        f"🎵 <b>NovaSessionbot — Pyrogram String</b>\n\n<code>{string_session}</code>\n\n⚠️ Ise kisi ke saath share mat karo.",
    )
    await app.disconnect()
    return string_session

async def telethon_start(phone: str):
    client = TelegramClient(StringSession(), API_ID, API_HASH)
    await client.connect()
    sent = await client.send_code_request(phone)
    return client, sent.phone_code_hash

async def telethon_finish(client: TelegramClient, phone: str, phone_code_hash: str, code: str, password: str | None = None):
    try:
        await client.sign_in(phone=phone, code=code, phone_code_hash=phone_code_hash)
    except Exception as e:
        if "SessionPasswordNeededError" in type(e).__name__:
            if not password:
                raise RuntimeError("2FA_REQUIRED")
            await client.sign_in(password=password)
        else:
            raise
    string_session = client.session.save()
    await client.send_message(
        "me",
        f"⚡ <b>NovaSessionbot — Telethon String</b>\n\n<code>{string_session}</code>\n\n⚠️ Ise kisi ke saath share mat karo.",
    )
    await client.disconnect()
    return string_session
