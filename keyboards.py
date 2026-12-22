from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from config import OWNER_URL, UPDATES_URL, SUPPORT_URL, HELP_URL, FSUB_CHANNELS
from fonts import sc

def styled_btn(label: str, url: str | None = None, callback_data: str | None = None, style: str | None = None) -> InlineKeyboardButton:
    # Standard Bot API does not accept `style`; keep hook for custom forks if needed.
    _ = style
    if url:
        return InlineKeyboardButton(label, url=url)
    return InlineKeyboardButton(label, callback_data=callback_data or "noop")

def start_keyboard() -> InlineKeyboardMarkup:
    rows = [
        [
            styled_btn(f"🎵 {sc('pyrogram v2')}", callback_data="gen:pyro_v2", style="primary"),
            styled_btn(f"⚡ {sc('telethon')}", callback_data="gen:telethon", style="primary"),
        ],
        [
            styled_btn(f"🎼 {sc('music pyro v2')}", callback_data="gen:music_pyro_v2", style="success"),
            styled_btn(f"🎧 {sc('music telethon')}", callback_data="gen:music_telethon", style="success"),
        ],
    ]

    links = []
    if OWNER_URL:
        links.append(styled_btn(f"👑 {sc('owner')}", url=OWNER_URL, style="danger"))
    if UPDATES_URL:
        links.append(styled_btn(f"📢 {sc('updates')}", url=UPDATES_URL, style="primary"))
    if HELP_URL:
        links.append(styled_btn(f"❓ {sc('help')}", url=HELP_URL, style="success"))
    if links:
        rows.append(links)

    if SUPPORT_URL:
        rows.append([styled_btn(f"💬 {sc('support')}", url=SUPPORT_URL, style="primary")])

    return InlineKeyboardMarkup(rows)

def fsub_keyboard(missing: list[tuple[str, str, str]]) -> InlineKeyboardMarkup:
    rows = [
        [styled_btn(f"➕ {sc('join')} {title}", url=url, style="primary")]
        for title, _, url in missing
    ]
    rows.append([styled_btn(f"✅ {sc('try again')}", callback_data="fsub:check", style="success")])
    return InlineKeyboardMarkup(rows)

def help_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                styled_btn(f"🎵 {sc('generate string')}", callback_data="back:start", style="success"),
                styled_btn(f"📢 {sc('updates')}", url=UPDATES_URL, style="primary"),
            ],
            [styled_btn(f"👑 {sc('owner')}", url=OWNER_URL, style="danger")],
        ]
    )
