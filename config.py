import os

API_ID = int(os.getenv("API_ID", "33295292"))
API_HASH = os.getenv("API_HASH", "30b8feaf998eebd94ae1853550fed543")
BOT_TOKEN = os.getenv("BOT_TOKEN", "9055976694:AAGYs_SSw7JmSK1CJB9UxnY_HWxngAEzRgE")
BOT_USERNAME = os.getenv("BOT_USERNAME", "NovaSessionbot")

MONGO_URL = os.getenv(
    "MONGO_URL",
    "mongodb+srv://gyt31202_db_user:B3WGTyQXfiu4N17D@nova.xrm7mhz.mongodb.net/nova_bot?retryWrites=true&w=majority",
)

OWNER_ID = int(os.getenv("OWNER_ID", "8724182918"))
OWNER_USERNAME = os.getenv("OWNER_USERNAME", "CoderNova")
OWNER_URL = os.getenv("OWNER_URL", f"https://t.me/{OWNER_USERNAME}")

UPDATES_URL = os.getenv("UPDATES_URL", "https://t.me/NovaBot_Update")
SUPPORT_URL = os.getenv("SUPPORT_URL", "https://t.me/+C7gu3hgdX3ljNTZh")
HELP_URL = os.getenv("HELP_URL", f"https://t.me/{BOT_USERNAME}?start=help")

START_IMAGE = os.getenv("START_IMAGE", "https://files.catbox.moe/gmtk7p.jpg")

# Log group ID set karo (e.g. -1001234567890). 0 rakhne par log send skip hoga.
LOG_GROUP_ID = int(os.getenv("LOG_GROUP_ID", "-1003947649552"))

FSUB_CHANNELS = [
    ("Novas Store", "Novas_Store", "https://t.me/Novas_Store"),
    ("Nova Coder", "Nova_coder", "https://t.me/Nova_coder"),
    ("NovaBot Update", "NovaBot_Update", "https://t.me/NovaBot_Update"),
]

PORT = int(os.getenv("PORT", "8080"))
