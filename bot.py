"""
BMT ULTIMATE AI — GLOBAL PREMIUM TELEGRAM BOT
Architecture: Single-File Production Build (Modular Namespaces)
Framework: python-telegram-bot v21.x (Async)
Database: SQLite3 (WAL Mode, Transactional, Persistent Disk Ready)
Theme: Premium Black + Gold | Languages: English & Bangla
"""

import asyncio
import html
import io
import json
import logging
import math
import os
import random
import re
import sqlite3
import sys
import time
import urllib.parse
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from functools import wraps
from typing import Any, Callable, Dict, List, Optional, Tuple
from flask import Flask
from threading import Thread

import aiohttp
from telegram import (
    BotCommand,
    ChatMember,
    ChatPermissions,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InputFile,
    Update,
)
from telegram.constants import ChatAction, ChatType, ParseMode
from telegram.error import BadRequest, Forbidden, RetryAfter, TelegramError
from telegram.ext import (
    Application,
    ApplicationBuilder,
    CallbackQueryHandler,
    ChatMemberHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)


app = Flask(__name__)

@app.route("/")
def home():
    return "BMT ULTIMATE AI IS ONLINE!"

@app.route("/health")
def health():
    return {"status": "online"}

def run_flask():
    port = int(os.environ.get("PORT", 10000))

    app.run(
        host="0.0.0.0",
        port=port,
        debug=False,
        use_reloader=False
    )

def start_flask():
    server = Thread(
        target=run_flask,
        daemon=True
    )
    server.start()
# ==============================================================================
# 1. CONFIGURATION & LOGGING
# ==============================================================================

logging.basicConfig(
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    level=logging.INFO,
    handlers=[logging.StreamHandler(sys.stdout)],
)
logging.getLogger("httpx").setLevel(logging.WARNING)
logger = logging.getLogger("BMT_ULTIMATE_AI")


class Config:
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "9070389160:AAFsiNkuwTHOVIgKqxcWZDBTH2oghXLaSBY").strip()
    OWNER_ID: int = int(os.getenv("OWNER_ID", "7276206449").strip() or 0)
    DATABASE_PATH: str = os.getenv("DATABASE_PATH", "bmt_ultimate.db").strip()
    TEXT_AI_API: str = os.getenv(
        "TEXT_AI_API", "https://text.pollinations.ai/"
    ).strip()
    IMAGE_AI_API: str = os.getenv(
        "IMAGE_AI_API", "https://image.pollinations.ai/"
    ).strip()
    API_TIMEOUT: int = int(os.getenv("API_TIMEOUT", "45"))
    RATE_LIMIT_SECONDS: float = float(os.getenv("RATE_LIMIT_SECONDS", "1.5"))
    SCHEMA_VERSION: int = 1


# ==============================================================================
# 2. BILINGUAL LOCALIZATION ENGINE (ENGLISH + BANGLA)
# ==============================================================================

STRINGS: Dict[str, Dict[str, str]] = {
    "en": {
        "welcome_title": "⚜️ <b>BMT ULTIMATE AI</b> ⚜️\n<i>Global Intelligence • Moderation • Economy • Arcade</i>",
        "welcome_body": (
            "Welcome, <b>{name}</b>!\n"
            "Your all-in-one autonomous assistant for private productivity and group management.\n\n"
            "◈ <b>Status:</b> Online & Operational\n"
            "◈ <b>Tier:</b> Global Public Access\n"
            "◈ <b>Language:</b> English 🇬🇧\n\n"
            "Select a module below to begin:"
        ),
        "btn_ai": "🤖 AI Assistant",
        "btn_img": "🎨 AI Image Generator",
        "btn_games": "🎮 Games Center",
        "btn_group": "🛡 Group Management",
        "btn_eco": "💰 Economy System",
        "btn_lb": "🏆 Leaderboard",
        "btn_lang": "🌐 Language Settings",
        "btn_profile": "👤 My Profile",
        "btn_stats": "📊 Statistics",
        "btn_settings": "⚙ Settings",
        "btn_help": "❓ Help & Commands",
        "btn_admin": "👑 Owner Panel",
        "btn_home": "🏠 Home",
        "btn_back": "🔙 Back",
        "btn_cancel": "❌ Cancel",
        "btn_confirm": "✅ Confirm",
        "btn_play_again": "🔄 Play Again",
        "maintenance_msg": "🚧 <b>System Maintenance</b>\nBMT ULTIMATE AI is currently undergoing scheduled upgrades. Please check back shortly.",
        "banned_msg": "⛔ <b>Access Suspended</b>\nYour account has been restricted from using BMT ULTIMATE AI.",
        "rate_limit": "⏳ Please wait a moment before sending another request.",
        "group_only": "⚠️ This command is designed for Telegram groups and supergroups.",
        "admin_only": "🛡 You need Administrator privileges in this chat to execute this action.",
        "bot_admin_req": "⚠️ I lack the required Administrator permissions in this group to perform this action.",
        "owner_only": "👑 Access Denied. Restricted to the Bot Owner.",
        "lang_updated": "✅ Language switched to <b>English 🇬🇧</b>.",
    },
    "bn": {
        "welcome_title": "⚜️ <b>BMT ULTIMATE AI</b> ⚜️\n<i>গ্লোবাল এআই • গ্রুপ ম্যানেজমেন্ট • ইকোনমি • গেমস</i>",
        "welcome_body": (
            "স্বাগতম, <b>{name}</b>!\n"
            "ব্যক্তিগত সহকারী এবং স্মার্ট গ্রুপ পরিচালনার জন্য আপনার পূর্ণাঙ্গ এআই প্ল্যাটফর্ম।\n\n"
            "◈ <b>অবস্থা:</b> সক্রিয় (Online)\n"
            "◈ <b>অ্যাক্সেস:</b> গ্লোবাল পাবলিক\n"
            "◈ <b>ভাষা:</b> বাংলা 🇧🇩\n\n"
            "শুরু করতে নিচের যেকোনো মেনু নির্বাচন করুন:"
        ),
        "btn_ai": "🤖 এআই অ্যাসিস্ট্যান্ট",
        "btn_img": "🎨 এআই ইমেজ জেনারেটর",
        "btn_games": "🎮 গেমস সেন্টার",
        "btn_group": "🛡 গ্রুপ ম্যানেজমেন্ট",
        "btn_eco": "💰 ইকোনমি সিস্টেম",
        "btn_lb": "🏆 লিডারবোর্ড",
        "btn_lang": "🌐 ভাষা পরিবর্তন",
        "btn_profile": "👤 আমার প্রোফাইল",
        "btn_stats": "📊 পরিসংখ্যান",
        "btn_settings": "⚙ সেটিংস",
        "btn_help": "❓ সাহায্য ও কমান্ড",
        "btn_admin": "👑 ওনার প্যানেল",
        "btn_home": "🏠 হোম",
        "btn_back": "🔙 পেছনে",
        "btn_cancel": "❌ বাতিল",
        "btn_confirm": "✅ নিশ্চিত করুন",
        "btn_play_again": "🔄 আবার খেলুন",
        "maintenance_msg": "🚧 <b>সিস্টেম রক্ষণাবেক্ষণ চলছে</b>\nবট আপগ্রেডের কাজ চলছে। অনুগ্রহ করে কিছুক্ষণ পর আবার চেষ্টা করুন।",
        "banned_msg": "⛔ <b>অ্যাক্সেস স্থগিত</b>\nআপনার অ্যাকাউন্টটি বট ব্যবহার থেকে নিষিদ্ধ করা হয়েছে।",
        "rate_limit": "⏳ অনুগ্রহ করে পরবর্তী অনুরোধের আগে সামান্য অপেক্ষা করুন।",
        "group_only": "⚠️ এই কমান্ডটি শুধুমাত্র টেলিগ্রাম গ্রুপের জন্য প্রযোজ্য।",
        "admin_only": "🛡 এই কাজটি করার জন্য আপনার গ্রুপ অ্যাডমিন অনুমতি প্রয়োজন।",
        "bot_admin_req": "⚠️ এই কাজটি করার জন্য গ্রুপে আমার প্রয়োজনীয় অ্যাডমিন অনুমতি নেই।",
        "owner_only": "👑 প্রবেশাধিকার সংরক্ষিত। শুধুমাত্র বট ওনার ব্যবহার করতে পারবেন।",
        "lang_updated": "✅ ভাষা পরিবর্তন করে <b>বাংলা 🇧🇩</b> করা হয়েছে।",
    },
}


def t(lang: str, key: str, **kwargs: Any) -> str:
    lang_code = lang if lang in STRINGS else "en"
    text = STRINGS[lang_code].get(key, STRINGS["en"].get(key, key))
    if kwargs:
        return text.format(**kwargs)
    return text


# ==============================================================================
# 3. DATABASE LAYER (SQLITE3 WITH TRANSACTIONS, INDEXES & MIGRATIONS)
# ==============================================================================


class DatabaseManager:
    def __init__(self, db_path: str):
        self.db_path = db_path
        db_dir = os.path.dirname(os.path.abspath(db_path))
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir, exist_ok=True)
        self._init_db()

    @contextmanager
    def connect(self):
        conn = sqlite3.connect(self.db_path, timeout=30.0, isolation_level=None)
        conn.row_factory = sqlite3.Row
        try:
            conn.execute("PRAGMA journal_mode=WAL;")
            conn.execute("PRAGMA synchronous=NORMAL;")
            conn.execute("PRAGMA foreign_keys=ON;")
            yield conn
        finally:
            conn.close()

    @contextmanager
    def transaction(self):
        with self.connect() as conn:
            try:
                conn.execute("BEGIN IMMEDIATE;")
                yield conn
                if conn.in_transaction:
                    conn.execute("COMMIT;")
            except Exception:
                if conn.in_transaction:
                    conn.execute("ROLLBACK;")
                raise

    def _init_db(self) -> None:
        # executescript() manages its own implicit transaction in Python's sqlite3
        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS schema_meta (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    version INTEGER NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    first_name TEXT,
                    last_name TEXT,
                    is_banned INTEGER DEFAULT 0,
                    afk_reason TEXT,
                    afk_since TEXT,
                    joined_at TEXT NOT NULL,
                    last_active TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS groups (
                    chat_id INTEGER PRIMARY KEY,
                    title TEXT,
                    chat_type TEXT,
                    is_active INTEGER DEFAULT 1,
                    added_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS user_settings (
                    user_id INTEGER PRIMARY KEY,
                    language TEXT DEFAULT 'en',
                    ai_persona TEXT DEFAULT 'balanced',
                    notifications INTEGER DEFAULT 1,
                    privacy_public INTEGER DEFAULT 1,
                    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS group_settings (
                    chat_id INTEGER PRIMARY KEY,
                    welcome_enabled INTEGER DEFAULT 1,
                    welcome_text TEXT DEFAULT 'Welcome {mention} to {title}! Read /rules to stay safe.',
                    goodbye_enabled INTEGER DEFAULT 0,
                    goodbye_text TEXT DEFAULT 'Goodbye {name}. We wish you well!',
                    antilink INTEGER DEFAULT 0,
                    antispam INTEGER DEFAULT 0,
                    flood_limit INTEGER DEFAULT 0,
                    captcha_enabled INTEGER DEFAULT 0,
                    autodelete_sec INTEGER DEFAULT 0,
                    rules_text TEXT DEFAULT '1. Be respectful.\n2. No spam or unauthorized links.\n3. Follow Telegram ToS.',
                    protected_admins TEXT DEFAULT '[]',
                    FOREIGN KEY (chat_id) REFERENCES groups(chat_id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS economy (
                    user_id INTEGER PRIMARY KEY,
                    balance INTEGER DEFAULT 500,
                    xp INTEGER DEFAULT 0,
                    level INTEGER DEFAULT 1,
                    last_daily TEXT,
                    last_weekly TEXT,
                    last_work TEXT,
                    total_earned INTEGER DEFAULT 500,
                    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS transactions (
                    tx_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    from_user INTEGER,
                    to_user INTEGER,
                    amount INTEGER NOT NULL,
                    tx_type TEXT NOT NULL,
                    note TEXT,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS game_sessions (
                    session_id TEXT PRIMARY KEY,
                    chat_id INTEGER NOT NULL,
                    host_id INTEGER NOT NULL,
                    game_type TEXT NOT NULL,
                    state_json TEXT NOT NULL,
                    status TEXT DEFAULT 'active',
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS game_scores (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    game_type TEXT NOT NULL,
                    wins INTEGER DEFAULT 0,
                    losses INTEGER DEFAULT 0,
                    draws INTEGER DEFAULT 0,
                    high_score INTEGER DEFAULT 0,
                    UNIQUE(user_id, game_type)
                );

                CREATE TABLE IF NOT EXISTS warnings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    chat_id INTEGER NOT NULL,
                    user_id INTEGER NOT NULL,
                    admin_id INTEGER NOT NULL,
                    reason TEXT,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS filters (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    chat_id INTEGER NOT NULL,
                    keyword TEXT NOT NULL,
                    reply_text TEXT NOT NULL,
                    UNIQUE(chat_id, keyword)
                );

                CREATE TABLE IF NOT EXISTS notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    chat_id INTEGER NOT NULL,
                    note_name TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_by INTEGER NOT NULL,
                    UNIQUE(chat_id, note_name)
                );

                CREATE TABLE IF NOT EXISTS moderation_logs (
                    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    chat_id INTEGER NOT NULL,
                    target_id INTEGER NOT NULL,
                    admin_id INTEGER NOT NULL,
                    action TEXT NOT NULL,
                    reason TEXT,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS achievements (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    code TEXT NOT NULL,
                    title TEXT NOT NULL,
                    unlocked_at TEXT NOT NULL,
                    UNIQUE(user_id, code)
                );

                CREATE TABLE IF NOT EXISTS ai_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS bot_settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                );

                CREATE INDEX IF NOT EXISTS idx_tx_users ON transactions(from_user, to_user);
                CREATE INDEX IF NOT EXISTS idx_warn_chat_user ON warnings(chat_id, user_id);
                CREATE INDEX IF NOT EXISTS idx_ai_user ON ai_history(user_id, id);
                CREATE INDEX IF NOT EXISTS idx_eco_bal ON economy(balance DESC, xp DESC);
                """
            )

        with self.transaction() as conn:
            now = datetime.now(timezone.utc).isoformat()
            conn.execute(
                """
                INSERT INTO schema_meta (id, version, updated_at)
                VALUES (1, ?, ?)
                ON CONFLICT(id) DO UPDATE SET version=excluded.version, updated_at=excluded.updated_at
                """,
                (Config.SCHEMA_VERSION, now),
            )
            defaults = {
                "maintenance_mode": "0",
                "ai_enabled": "1",
                "image_enabled": "1",
                "games_enabled": "1",
                "daily_reward": "250",
                "weekly_reward": "1500",
                "work_min": "80",
                "work_max": "220",
                "game_win_coins": "100",
                "game_win_xp": "50",
                "support_link": "",
            }
            for k, v in defaults.items():
                conn.execute(
                    "INSERT OR IGNORE INTO bot_settings (key, value) VALUES (?, ?)",
                    (k, v),
                )
        logger.info("SQLite database initialized successfully at %s", self.db_path)

    def get_setting(self, key: str, default: str = "") -> str:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT value FROM bot_settings WHERE key = ?", (key,)
            ).fetchone()
            return row["value"] if row else default

    def set_setting(self, key: str, value: str) -> None:
        with self.transaction() as conn:
            conn.execute(
                "INSERT INTO bot_settings (key, value) VALUES (?, ?) "
                "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                (key, value),
            )

    def ensure_user(self, tg_user) -> Dict[str, Any]:
        if not tg_user:
            return {}
        now = datetime.now(timezone.utc).isoformat()
        with self.transaction() as conn:
            conn.execute(
                """
                INSERT INTO users (user_id, username, first_name, last_name, joined_at, last_active)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET
                    username = excluded.username,
                    first_name = excluded.first_name,
                    last_name = excluded.last_name,
                    last_active = excluded.last_active
                """,
                (
                    tg_user.id,
                    tg_user.username,
                    tg_user.first_name,
                    tg_user.last_name,
                    now,
                    now,
                ),
            )
            conn.execute(
                "INSERT OR IGNORE INTO user_settings (user_id) VALUES (?)",
                (tg_user.id,),
            )
            conn.execute(
                "INSERT OR IGNORE INTO economy (user_id) VALUES (?)",
                (tg_user.id,),
            )
            row = conn.execute(
                """
                SELECT u.*, us.language, us.ai_persona, us.notifications, us.privacy_public,
                       e.balance, e.xp, e.level
                FROM users u
                JOIN user_settings us ON u.user_id = us.user_id
                JOIN economy e ON u.user_id = e.user_id
                WHERE u.user_id = ?
                """,
                (tg_user.id,),
            ).fetchone()
            return dict(row) if row else {}

    def ensure_group(self, chat) -> Dict[str, Any]:
        now = datetime.now(timezone.utc).isoformat()
        with self.transaction() as conn:
            conn.execute(
                """
                INSERT INTO groups (chat_id, title, chat_type, is_active, added_at, updated_at)
                VALUES (?, ?, ?, 1, ?, ?)
                ON CONFLICT(chat_id) DO UPDATE SET
                    title = excluded.title,
                    chat_type = excluded.chat_type,
                    is_active = 1,
                    updated_at = excluded.updated_at
                """,
                (chat.id, chat.title or "Group", chat.type, now, now),
            )
            conn.execute(
                "INSERT OR IGNORE INTO group_settings (chat_id) VALUES (?)",
                (chat.id,),
            )
            row = conn.execute(
                """
                SELECT g.*, gs.*
                FROM groups g
                JOIN group_settings gs ON g.chat_id = gs.chat_id
                WHERE g.chat_id = ?
                """,
                (chat.id,),
            ).fetchone()
            return dict(row) if row else {}

    def add_reward(
        self, user_id: int, coins: int, xp: int, reason: str = "reward"
    ) -> Tuple[int, int, bool]:
        """Atomically adds coins and XP, handles level-ups, and returns (new_balance, new_level, leveled_up)."""
        now = datetime.now(timezone.utc).isoformat()
        with self.transaction() as conn:
            conn.execute("INSERT OR IGNORE INTO economy (user_id) VALUES (?)", (user_id,))
            row = conn.execute(
                "SELECT balance, xp, level FROM economy WHERE user_id = ?", (user_id,)
            ).fetchone()
            new_bal = max(0, row["balance"] + coins)
            new_xp = max(0, row["xp"] + xp)
            old_lvl = row["level"]
            new_lvl = max(1, int(math.sqrt(new_xp / 100)) + 1)
            conn.execute(
                """
                UPDATE economy
                SET balance = ?, xp = ?, level = ?,
                    total_earned = total_earned + CASE WHEN ? > 0 THEN ? ELSE 0 END
                WHERE user_id = ?
                """,
                (new_bal, new_xp, new_lvl, coins, coins, user_id),
            )
            if coins != 0:
                conn.execute(
                    """
                    INSERT INTO transactions (from_user, to_user, amount, tx_type, note, created_at)
                    VALUES (NULL, ?, ?, ?, ?, ?)
                    """,
                    (user_id, coins, reason, reason, now),
                )
            if new_lvl >= 5:
                conn.execute(
                    "INSERT OR IGNORE INTO achievements (user_id, code, title, unlocked_at) VALUES (?, 'LVL5', '⭐ Rising Star (Level 5)', ?)",
                    (user_id, now),
                )
            if new_bal >= 5000:
                conn.execute(
                    "INSERT OR IGNORE INTO achievements (user_id, code, title, unlocked_at) VALUES (?, 'RICH5K', '💎 Gold Vault (5,000 Coins)', ?)",
                    (user_id, now),
                )
            return new_bal, new_lvl, new_lvl > old_lvl

    def unlock_achievement(self, user_id: int, code: str, title: str) -> bool:
        now = datetime.now(timezone.utc).isoformat()
        with self.transaction() as conn:
            cur = conn.execute(
                "INSERT OR IGNORE INTO achievements (user_id, code, title, unlocked_at) VALUES (?, ?, ?, ?)",
                (user_id, code, title, now),
            )
            return cur.rowcount > 0


db = DatabaseManager(Config.DATABASE_PATH)


# ==============================================================================
# 4. SERVICES: POLLINATIONS TEXT AI & IMAGE AI
# ==============================================================================


class AIService:
    @staticmethod
    def _build_text_url(prompt: str) -> str:
        base = Config.TEXT_AI_API.rstrip("/")
        encoded = urllib.parse.quote(prompt, safe="")
        if "pollinations.ai/" in base and not base.endswith("pollinations.ai"):
            return f"{base}?prompt={encoded}"
        return f"{base}/{encoded}"

    @classmethod
    async def generate_text(
        cls, user_id: int, prompt: str, persona: str = "balanced", lang: str = "en"
    ) -> str:
        if db.get_setting("ai_enabled", "1") != "1":
            return "⚠️ AI Assistant is temporarily disabled by the administrator."

        clean_prompt = prompt.strip()[:2000]
        if not clean_prompt:
            return "⚠️ Please provide a valid question or prompt."

        now = datetime.now(timezone.utc).isoformat()
        with db.transaction() as conn:
            conn.execute(
                "INSERT INTO ai_history (user_id, role, content, created_at) VALUES (?, 'user', ?, ?)",
                (user_id, clean_prompt, now),
            )
            rows = conn.execute(
                "SELECT role, content FROM ai_history WHERE user_id = ? ORDER BY id DESC LIMIT 6",
                (user_id,),
            ).fetchall()

        history_lines = []
        for r in reversed(rows):
            prefix = "User" if r["role"] == "user" else "Assistant"
            history_lines.append(f"{prefix}: {r['content']}")

        lang_hint = "Respond in Bengali (Bangla)." if lang == "bn" else "Respond in English."
        persona_map = {
            "balanced": "You are BMT ULTIMATE AI, a helpful, concise, intelligent assistant.",
            "coder": "You are BMT ULTIMATE AI (Code Expert). Provide clean, accurate code and technical explanations.",
            "creative": "You are BMT ULTIMATE AI (Creative Writer). Write vivid, imaginative, engaging prose.",
            "teacher": "You are BMT ULTIMATE AI (Tutor). Explain concepts step-by-step clearly.",
        }
        sys_instruction = f"{persona_map.get(persona, persona_map['balanced'])} {lang_hint}"
        full_prompt = f"{sys_instruction}\n\nConversation:\n" + "\n".join(history_lines) + "\nAssistant:"

        primary_url = cls._build_text_url(full_prompt)
        fallback_url = f"https://text.pollinations.ai/{urllib.parse.quote(full_prompt, safe='')}"

        timeout = aiohttp.ClientTimeout(total=Config.API_TIMEOUT)
        headers = {"User-Agent": "BMT-Ultimate-AI-Bot/1.0", "Accept": "text/plain, application/json"}

        async with aiohttp.ClientSession(timeout=timeout, headers=headers) as session:
            for url in (primary_url, fallback_url):
                try:
                    async with session.get(url) as resp:
                        if resp.status == 200:
                            raw_text = await resp.text()
                            reply = cls._parse_response(raw_text).strip()
                            if reply:
                                reply = reply[:3800]
                                with db.transaction() as conn:
                                    conn.execute(
                                        "INSERT INTO ai_history (user_id, role, content, created_at) VALUES (?, 'assistant', ?, ?)",
                                        (user_id, reply, datetime.now(timezone.utc).isoformat()),
                                    )
                                db.unlock_achievement(user_id, "FIRST_AI", "🤖 AI Explorer (First AI Chat)")
                                return reply
                except asyncio.TimeoutError:
                    logger.warning("Text AI timeout on %s", url[:60])
                except Exception as exc:
                    logger.warning("Text AI error on %s: %s", url[:60], exc)

        return (
            "⚠️ The AI service is experiencing high traffic right now. "
            "Please try again in a few moments."
        )

    @staticmethod
    def _parse_response(raw: str) -> str:
        raw = raw.strip()
        if raw.startswith("{"):
            try:
                data = json.loads(raw)
                if isinstance(data, dict):
                    for key in ("response", "text", "content", "message", "output"):
                        if key in data and isinstance(data[key], str):
                            return data[key]
                    if "choices" in data and data["choices"]:
                        return data["choices"][0].get("message", {}).get("content", raw)
            except json.JSONDecodeError:
                pass
        return raw

    @classmethod
    async def generate_image(cls, user_id: int, prompt: str) -> Tuple[Optional[bytes], str]:
        if db.get_setting("image_enabled", "1") != "1":
            return None, "⚠️ AI Image Generator is temporarily disabled by the administrator."

        clean_prompt = re.sub(r"\s+", " ", prompt).strip()
        if len(clean_prompt) < 3:
            return None, "⚠️ Prompt is too short. Please describe the image in at least 3 characters."
        if len(clean_prompt) > 500:
            clean_prompt = clean_prompt[:500]

        base = Config.IMAGE_AI_API.rstrip("/")
        encoded = urllib.parse.quote(clean_prompt, safe="")
        seed = random.randint(1000, 999999)
        url = f"{base}/{encoded}?width=1024&height=1024&seed={seed}&nologo=true"

        timeout = aiohttp.ClientTimeout(total=60)
        headers = {"User-Agent": "BMT-Ultimate-AI-Bot/1.0"}
        try:
            async with aiohttp.ClientSession(timeout=timeout, headers=headers) as session:
                async with session.get(url) as resp:
                    if resp.status != 200:
                        logger.warning("Image AI HTTP %s", resp.status)
                        return None, "⚠️ Image generation service returned an error. Please try again later."
                    content_type = resp.headers.get("Content-Type", "")
                    img_bytes = await resp.read()
                    if not img_bytes or len(img_bytes) < 1024 or "text/html" in content_type:
                        return None, "⚠️ Invalid image received from generator. Please refine your prompt."
                    db.unlock_achievement(user_id, "FIRST_IMG", "🎨 Visionary Artist (First AI Image)")
                    return img_bytes, "OK"
        except asyncio.TimeoutError:
            return None, "⏳ Image generation timed out. Please try a simpler prompt."
        except Exception as exc:
            logger.error("Image AI exception: %s", exc)
            return None, "⚠️ Unable to connect to the image service right now."


# ==============================================================================
# 5. UTILITIES: PERMISSIONS, RATE LIMITING, HELPERS
# ==============================================================================

_USER_COOLDOWNS: Dict[Tuple[int, str], float] = {}
_FLOOD_TRACKER: Dict[Tuple[int, int], List[float]] = {}


def check_cooldown(user_id: int, bucket: str = "global", seconds: float = Config.RATE_LIMIT_SECONDS) -> float:
    now = time.monotonic()
    key = (user_id, bucket)
    last = _USER_COOLDOWNS.get(key, 0.0)
    if now - last < seconds:
        return round(seconds - (now - last), 1)
    _USER_COOLDOWNS[key] = now
    return 0.0


def safe_html(text: Any) -> str:
    return html.escape(str(text or ""))


async def is_user_admin(chat, user_id: int) -> bool:
    if user_id == Config.OWNER_ID:
        return True
    if chat.type == ChatType.PRIVATE:
        return True
    try:
        member = await chat.get_member(user_id)
        return member.status in (ChatMember.ADMINISTRATOR, ChatMember.OWNER)
    except TelegramError:
        return False


async def get_bot_member(chat, bot_id: int) -> Optional[ChatMember]:
    try:
        return await chat.get_member(bot_id)
    except TelegramError:
        return None


def is_protected_target(chat_id: int, target_id: int, bot_id: int) -> bool:
    if target_id in (Config.OWNER_ID, bot_id):
        return True
    with db.connect() as conn:
        row = conn.execute(
            "SELECT protected_admins FROM group_settings WHERE chat_id = ?", (chat_id,)
        ).fetchone()
        if row and row["protected_admins"]:
            try:
                protected = json.loads(row["protected_admins"])
                if target_id in protected:
                    return True
            except json.JSONDecodeError:
                pass
    return False


def guard(group_only: bool = False, admin_only: bool = False, owner_only: bool = False):
    """Unified access, ban, maintenance, and rate-limit decorator."""

    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE, *args, **kwargs):
            user = update.effective_user
            chat = update.effective_chat
            if not user:
                return

            user_data = db.ensure_user(user)
            lang = user_data.get("language", "en")

            if owner_only and user.id != Config.OWNER_ID:
                msg = t(lang, "owner_only")
                if update.callback_query:
                    await update.callback_query.answer(msg, show_alert=True)
                elif update.effective_message:
                    await update.effective_message.reply_text(msg, parse_mode=ParseMode.HTML)
                return

            if user.id != Config.OWNER_ID:
                if user_data.get("is_banned"):
                    msg = t(lang, "banned_msg")
                    if update.callback_query:
                        await update.callback_query.answer("Account suspended.", show_alert=True)
                    elif update.effective_message:
                        await update.effective_message.reply_text(msg, parse_mode=ParseMode.HTML)
                    return

                if db.get_setting("maintenance_mode", "0") == "1":
                    msg = t(lang, "maintenance_msg")
                    if update.callback_query:
                        await update.callback_query.answer("Maintenance mode active.", show_alert=True)
                    elif update.effective_message:
                        await update.effective_message.reply_text(msg, parse_mode=ParseMode.HTML)
                    return

                rem = check_cooldown(user.id, "cmd", 1.0)
                if rem > 0 and not update.callback_query:
                    return

            if chat and chat.type in (ChatType.GROUP, ChatType.SUPERGROUP):
                db.ensure_group(chat)
            elif group_only:
                msg = t(lang, "group_only")
                if update.callback_query:
                    await update.callback_query.answer(msg, show_alert=True)
                elif update.effective_message:
                    await update.effective_message.reply_text(msg, parse_mode=ParseMode.HTML)
                return

            if admin_only and chat and chat.type in (ChatType.GROUP, ChatType.SUPERGROUP):
                if not await is_user_admin(chat, user.id):
                    msg = t(lang, "admin_only")
                    if update.callback_query:
                        await update.callback_query.answer(msg, show_alert=True)
                    elif update.effective_message:
                        await update.effective_message.reply_text(msg, parse_mode=ParseMode.HTML)
                    return

            return await func(update, context, *args, **kwargs)

        return wrapper

    return decorator


# ==============================================================================
# 6. INLINE KEYBOARDS (PREMIUM BLACK & GOLD DESIGN)
# ==============================================================================


class Keyboards:
    @staticmethod
    def main_menu(lang: str = "en", is_owner: bool = False) -> InlineKeyboardMarkup:
        rows = [
            [
                InlineKeyboardButton(t(lang, "btn_ai"), callback_data="menu:ai"),
                InlineKeyboardButton(t(lang, "btn_img"), callback_data="menu:image"),
            ],
            [
                InlineKeyboardButton(t(lang, "btn_games"), callback_data="menu:games"),
                InlineKeyboardButton(t(lang, "btn_group"), callback_data="menu:group"),
            ],
            [
                InlineKeyboardButton(t(lang, "btn_eco"), callback_data="menu:economy"),
                InlineKeyboardButton(t(lang, "btn_lb"), callback_data="menu:leaderboard"),
            ],
            [
                InlineKeyboardButton(t(lang, "btn_profile"), callback_data="menu:profile"),
                InlineKeyboardButton(t(lang, "btn_stats"), callback_data="menu:stats"),
            ],
            [
                InlineKeyboardButton(t(lang, "btn_lang"), callback_data="menu:lang"),
                InlineKeyboardButton(t(lang, "btn_settings"), callback_data="menu:settings"),
            ],
            [InlineKeyboardButton(t(lang, "btn_help"), callback_data="menu:help:1")],
        ]
        if is_owner:
            rows.append([InlineKeyboardButton(t(lang, "btn_admin"), callback_data="admin:home")])
        return InlineKeyboardMarkup(rows)

    @staticmethod
    def back_home(lang: str = "en", back_cb: str = "menu:home") -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton(t(lang, "btn_back"), callback_data=back_cb),
                    InlineKeyboardButton(t(lang, "btn_home"), callback_data="menu:home"),
                ]
            ]
        )

    @staticmethod
    def ai_menu(lang: str = "en", current_persona: str = "balanced") -> InlineKeyboardMarkup:
        personas = [
            ("⚖️ Balanced", "balanced"),
            ("💻 Coder", "coder"),
            ("✍️ Creative", "creative"),
            ("🎓 Tutor", "teacher"),
        ]
        p_buttons = [
            InlineKeyboardButton(
                f"{'✅ ' if code == current_persona else ''}{label}",
                callback_data=f"ai:persona:{code}",
            )
            for label, code in personas
        ]
        return InlineKeyboardMarkup(
            [
                [InlineKeyboardButton("💬 Start AI Chat Session", callback_data="ai:prompt")],
                p_buttons[:2],
                p_buttons[2:],
                [InlineKeyboardButton("🗑 Clear Chat History", callback_data="ai:clear")],
                [InlineKeyboardButton(t(lang, "btn_home"), callback_data="menu:home")],
            ]
        )

    @staticmethod
    def games_menu(lang: str = "en") -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("🔢 Number Guess", callback_data="game:start:numberguess"),
                    InlineKeyboardButton("✂️ Rock Paper Scissors", callback_data="game:start:rps"),
                ],
                [
                    InlineKeyboardButton("🎲 Dice Challenge", callback_data="game:start:dice"),
                    InlineKeyboardButton("❓ Quiz Challenge", callback_data="game:start:quiz"),
                ],
                [
                    InlineKeyboardButton("🧮 Math Challenge", callback_data="game:start:mathgame"),
                    InlineKeyboardButton("🔤 Word Scramble", callback_data="game:start:wordscramble"),
                ],
                [
                    InlineKeyboardButton("🧩 Riddle Challenge", callback_data="game:start:riddle"),
                    InlineKeyboardButton("🪙 Coin Flip", callback_data="game:start:coinflip"),
                ],
                [
                    InlineKeyboardButton("⭕ Tic-Tac-Toe", callback_data="game:start:tictactoe"),
                    InlineKeyboardButton("👥 Multiplayer Quiz", callback_data="game:start:multiplayerquiz"),
                ],
                [InlineKeyboardButton(t(lang, "btn_home"), callback_data="menu:home")],
            ]
        )

    @staticmethod
    def economy_menu(lang: str = "en") -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("🎁 Daily Reward", callback_data="eco:daily"),
                    InlineKeyboardButton("🗓 Weekly Reward", callback_data="eco:weekly"),
                ],
                [
                    InlineKeyboardButton("💼 Work Shift", callback_data="eco:work"),
                    InlineKeyboardButton("🏅 Achievements", callback_data="eco:achievements"),
                ],
                [
                    InlineKeyboardButton("🏆 Top Balances", callback_data="menu:leaderboard"),
                    InlineKeyboardButton("👤 My Wallet", callback_data="menu:profile"),
                ],
                [InlineKeyboardButton(t(lang, "btn_home"), callback_data="menu:home")],
            ]
        )

    @staticmethod
    def admin_menu() -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("📊 Bot Statistics", callback_data="admin:stats"),
                    InlineKeyboardButton("🗄 DB Statistics", callback_data="admin:db"),
                ],
                [
                    InlineKeyboardButton("📢 Broadcast", callback_data="admin:broadcast"),
                    InlineKeyboardButton("👥 Group Overview", callback_data="admin:groups"),
                ],
                [
                    InlineKeyboardButton("🚫 Ban User", callback_data="admin:ban_prompt"),
                    InlineKeyboardButton("✅ Unban User", callback_data="admin:unban_prompt"),
                ],
                [
                    InlineKeyboardButton("🚧 Toggle Maintenance", callback_data="admin:toggle:maintenance_mode"),
                    InlineKeyboardButton("🤖 Toggle Text AI", callback_data="admin:toggle:ai_enabled"),
                ],
                [
                    InlineKeyboardButton("🎨 Toggle Image AI", callback_data="admin:toggle:image_enabled"),
                    InlineKeyboardButton("🎮 Toggle Games", callback_data="admin:toggle:games_enabled"),
                ],
                [
                    InlineKeyboardButton("💰 Economy Config", callback_data="admin:eco_info"),
                    InlineKeyboardButton("🔄 Restart Guide", callback_data="admin:restart_info"),
                ],
                [
                    InlineKeyboardButton("🏠 Main Menu", callback_data="menu:home"),
                    InlineKeyboardButton("❌ Close Panel", callback_data="admin:close"),
                ],
            ]
        )


# ==============================================================================
# 7. GAMES ENGINE (10 COMPLETE INTERACTIVE GAMES + MULTIPLAYER QUIZ)
# ==============================================================================

QUIZ_BANK = [
    ("Which planet has the most moons in our Solar System?", ["Saturn", "Jupiter", "Uranus", "Neptune"], 0),
    ("What is the chemical symbol for Gold?", ["Au", "Ag", "Gd", "Go"], 0),
    ("Which programming language is named after a British comedy group?", ["Python", "Ruby", "Perl", "Java"], 0),
    ("What is the largest ocean on Earth?", ["Pacific Ocean", "Atlantic Ocean", "Indian Ocean", "Arctic Ocean"], 0),
    ("In computing, what does CPU stand for?", ["Central Processing Unit", "Computer Personal Unit", "Central Program Utility", "Core Processing Unit"], 0),
    ("Which country is known as the Land of the Rising Sun?", ["Japan", "South Korea", "Thailand", "Vietnam"], 0),
    ("What is the hardest natural substance on Earth?", ["Diamond", "Graphene", "Titanium", "Quartz"], 0),
    ("How many continents are there on Earth?", ["7", "5", "6", "8"], 0),
    ("What is the speed of light in vacuum (approx)?", ["300,000 km/s", "150,000 km/s", "30,000 km/s", "3,000 km/s"], 0),
    ("Which data structure uses LIFO (Last In, First Out)?", ["Stack", "Queue", "Tree", "Graph"], 0),
]

RIDDLE_BANK = [
    ("I speak without a mouth and hear without ears. I have no body, but I come alive with wind. What am I?", ["An Echo", "A Shadow", "A Cloud", "A River"], 0),
    ("The more of me you take, the more you leave behind. What am I?", ["Footsteps", "Time", "Memories", "Breath"], 0),
    ("What has keys that open no locks, space but no room, and you can enter but not go outside?", ["A Keyboard", "A Map", "A Piano", "A Book"], 0),
    ("What gets wetter the more it dries?", ["A Towel", "A Sponge", "The Sun", "Rain"], 0),
    ("I have cities, but no houses. I have mountains, but no trees. I have water, but no fish. What am I?", ["A Map", "A Dream", "A Painting", "A Globe"], 0),
]

SCRAMBLE_WORDS = [
    "PYTHON", "TELEGRAM", "DATABASE", "ALGORITHM", "UNIVERSE",
    "QUANTUM", "DIAMOND", "KEYBOARD", "NETWORK", "SECURITY",
    "ECLIPSE", "GALAXY", "PYRAMID", "VOLCANO", "DOLPHIN",
]

ACTIVE_GAMES: Dict[str, Dict[str, Any]] = {}
MULTIPLAYER_SESSIONS: Dict[str, Dict[str, Any]] = {}


def record_game_result(user_id: int, game_type: str, result: str, score: int = 0) -> Tuple[int, int]:
    """Updates game_scores and awards economy coins + XP on win."""
    win_inc = 1 if result == "win" else 0
    loss_inc = 1 if result == "loss" else 0
    draw_inc = 1 if result == "draw" else 0
    with db.transaction() as conn:
        conn.execute(
            """
            INSERT INTO game_scores (user_id, game_type, wins, losses, draws, high_score)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(user_id, game_type) DO UPDATE SET
                wins = wins + excluded.wins,
                losses = losses + excluded.losses,
                draws = draws + excluded.draws,
                high_score = MAX(high_score, excluded.high_score)
            """,
            (user_id, game_type, win_inc, loss_inc, draw_inc, score),
        )
    if result == "win":
        coins = int(db.get_setting("game_win_coins", "100"))
        xp = int(db.get_setting("game_win_xp", "50"))
        db.add_reward(user_id, coins, xp, f"game_win:{game_type}")
        db.unlock_achievement(user_id, "FIRST_WIN", "🏆 Arena Champion (First Game Win)")
        return coins, xp
    if result == "draw":
        db.add_reward(user_id, 25, 15, f"game_draw:{game_type}")
        return 25, 15
    return 0, 0


class GameEngine:
    @staticmethod
    def _post_game_kb(game_code: str) -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("🔄 Play Again", callback_data=f"game:start:{game_code}"),
                    InlineKeyboardButton("🎮 All Games", callback_data="menu:games"),
                ],
                [InlineKeyboardButton("🏠 Home", callback_data="menu:home")],
            ]
        )

    @classmethod
    async def launch_game(cls, update: Update, context: ContextTypes.DEFAULT_TYPE, game_code: str) -> None:
        if db.get_setting("games_enabled", "1") != "1":
            msg = "⚠️ Games Center is temporarily disabled by the administrator."
            if update.callback_query:
                await update.callback_query.answer(msg, show_alert=True)
            else:
                await update.effective_message.reply_text(msg)
            return

        user = update.effective_user
        chat = update.effective_chat
        key = f"{chat.id}:{user.id}"

        if game_code == "numberguess":
            target = random.randint(1, 20)
            ACTIVE_GAMES[key] = {"type": "numberguess", "target": target, "attempts": 4}
            rows = []
            nums = list(range(1, 21))
            for i in range(0, 20, 5):
                rows.append(
                    [InlineKeyboardButton(str(n), callback_data=f"gact:ng:{n}") for n in nums[i : i + 5]]
                )
            rows.append([InlineKeyboardButton("❌ Cancel Game", callback_data="game:cancel")])
            text = (
                "🔢 <b>NUMBER GUESS CHALLENGE</b>\n\n"
                "I have locked a secret number between <b>1 and 20</b>.\n"
                "You have <b>4 attempts</b> to crack it!"
            )
            kb = InlineKeyboardMarkup(rows)

        elif game_code == "rps":
            ACTIVE_GAMES[key] = {"type": "rps"}
            text = "✂️ <b>ROCK • PAPER • SCISSORS</b>\n\nChoose your weapon against BMT AI:"
            kb = InlineKeyboardMarkup(
                [
                    [
                        InlineKeyboardButton("🪨 Rock", callback_data="gact:rps:rock"),
                        InlineKeyboardButton("📄 Paper", callback_data="gact:rps:paper"),
                        InlineKeyboardButton("✂️ Scissors", callback_data="gact:rps:scissors"),
                    ],
                    [InlineKeyboardButton("❌ Cancel Game", callback_data="game:cancel")],
                ]
            )

        elif game_code == "dice":
            ACTIVE_GAMES[key] = {"type": "dice"}
            text = "🎲 <b>HIGH ROLLER DICE CHALLENGE</b>\n\nRoll two dice against the House. Highest sum wins!"
            kb = InlineKeyboardMarkup(
                [
                    [InlineKeyboardButton("🎲 Roll Dice Now!", callback_data="gact:dice:roll")],
                    [InlineKeyboardButton("❌ Cancel Game", callback_data="game:cancel")],
                ]
            )

        elif game_code == "quiz":
            q_text, options, correct_idx = random.choice(QUIZ_BANK)
            indexed = list(enumerate(options))
            random.shuffle(indexed)
            new_correct = next(i for i, (orig_i, _) in enumerate(indexed) if orig_i == correct_idx)
            shuffled_opts = [opt for _, opt in indexed]
            ACTIVE_GAMES[key] = {"type": "quiz", "correct": new_correct, "answer": shuffled_opts[new_correct]}
            rows = [
                [InlineKeyboardButton(f"{chr(65+i)}. {opt}", callback_data=f"gact:quiz:{i}")]
                for i, opt in enumerate(shuffled_opts)
            ]
            rows.append([InlineKeyboardButton("❌ Cancel Game", callback_data="game:cancel")])
            text = f"❓ <b>TRIVIA QUIZ CHALLENGE</b>\n\n<b>Question:</b>\n{safe_html(q_text)}"
            kb = InlineKeyboardMarkup(rows)

        elif game_code == "mathgame":
            a, b = random.randint(12, 65), random.randint(8, 45)
            op = random.choice(["+", "-", "*"])
            if op == "*":
                a, b = random.randint(4, 15), random.randint(4, 15)
                ans = a * b
            elif op == "+":
                ans = a + b
            else:
                ans = a - b
            choices = {ans}
            while len(choices) < 4:
                choices.add(ans + random.choice([-12, -7, -3, -1, 1, 3, 7, 11, 15]))
            choice_list = list(choices)
            random.shuffle(choice_list)
            ACTIVE_GAMES[key] = {"type": "mathgame", "answer": ans}
            rows = [
                [
                    InlineKeyboardButton(str(choice_list[0]), callback_data=f"gact:math:{choice_list[0]}"),
                    InlineKeyboardButton(str(choice_list[1]), callback_data=f"gact:math:{choice_list[1]}"),
                ],
                [
                    InlineKeyboardButton(str(choice_list[2]), callback_data=f"gact:math:{choice_list[2]}"),
                    InlineKeyboardButton(str(choice_list[3]), callback_data=f"gact:math:{choice_list[3]}"),
                ],
                [InlineKeyboardButton("❌ Cancel Game", callback_data="game:cancel")],
            ]
            text = f"🧮 <b>SPEED MATH CHALLENGE</b>\n\nSolve: <code>{a} {op} {b} = ?</code>"
            kb = InlineKeyboardMarkup(rows)

        elif game_code == "wordscramble":
            word = random.choice(SCRAMBLE_WORDS)
            letters = list(word)
            while "".join(letters) == word:
                random.shuffle(letters)
            scrambled = " ".join(letters)
            distractors = random.sample([w for w in SCRAMBLE_WORDS if w != word], 3)
            opts = [word] + distractors
            random.shuffle(opts)
            ACTIVE_GAMES[key] = {"type": "wordscramble", "word": word}
            rows = [
                [InlineKeyboardButton(opt, callback_data=f"gact:scramble:{opt}")]
                for opt in opts
            ]
            rows.append([InlineKeyboardButton("❌ Cancel Game", callback_data="game:cancel")])
            text = (
                f"🔤 <b>WORD SCRAMBLE</b>\n\n"
                f"Unscramble the letters:\n<b><code>{scrambled}</code></b>"
            )
            kb = InlineKeyboardMarkup(rows)

        elif game_code == "riddle":
            r_text, options, correct_idx = random.choice(RIDDLE_BANK)
            indexed = list(enumerate(options))
            random.shuffle(indexed)
            new_correct = next(i for i, (orig_i, _) in enumerate(indexed) if orig_i == correct_idx)
            shuffled_opts = [opt for _, opt in indexed]
            ACTIVE_GAMES[key] = {"type": "riddle", "correct": new_correct, "answer": shuffled_opts[new_correct]}
            rows = [
                [InlineKeyboardButton(opt, callback_data=f"gact:riddle:{i}")]
                for i, opt in enumerate(shuffled_opts)
            ]
            rows.append([InlineKeyboardButton("❌ Cancel Game", callback_data="game:cancel")])
            text = f"🧩 <b>RIDDLE CHALLENGE</b>\n\n<i>{safe_html(r_text)}</i>"
            kb = InlineKeyboardMarkup(rows)

        elif game_code == "coinflip":
            ACTIVE_GAMES[key] = {"type": "coinflip"}
            text = "🪙 <b>GOLD COIN FLIP</b>\n\nCall the toss in mid-air:"
            kb = InlineKeyboardMarkup(
                [
                    [
                        InlineKeyboardButton("👑 Heads", callback_data="gact:coin:Heads"),
                        InlineKeyboardButton("🦅 Tails", callback_data="gact:coin:Tails"),
                    ],
                    [InlineKeyboardButton("❌ Cancel Game", callback_data="game:cancel")],
                ]
            )

        elif game_code == "tictactoe":
            board = [" "] * 9
            ACTIVE_GAMES[key] = {"type": "tictactoe", "board": board}
            text = "⭕ <b>TIC-TAC-TOE (You ❌ vs AI ⭕)</b>\n\nTap any empty cell to make your move:"
            kb = cls._ttt_keyboard(board)

        elif game_code == "multiplayerquiz":
            sess_id = f"mpq_{chat.id}_{random.randint(1000, 9999)}"
            MULTIPLAYER_SESSIONS[sess_id] = {
                "id": sess_id,
                "chat_id": chat.id,
                "host_id": user.id,
                "max_players": 8,
                "players": {user.id: {"name": user.first_name or "Player", "score": 0}},
                "status": "lobby",
                "q_index": 0,
                "questions": random.sample(QUIZ_BANK, 5),
                "answered_current": set(),
            }
            text = cls._mpq_lobby_text(MULTIPLAYER_SESSIONS[sess_id])
            kb = cls._mpq_lobby_kb(sess_id)
        else:
            return

        if update.callback_query:
            await update.callback_query.edit_message_text(text, reply_markup=kb, parse_mode=ParseMode.HTML)
        else:
            await update.effective_message.reply_text(text, reply_markup=kb, parse_mode=ParseMode.HTML)

    @staticmethod
    def _ttt_keyboard(board: List[str]) -> InlineKeyboardMarkup:
        symbols = {"X": "❌", "O": "⭕", " ": "▫️"}
        rows = []
        for r in range(3):
            row = []
            for c in range(3):
                idx = r * 3 + c
                row.append(InlineKeyboardButton(symbols[board[idx]], callback_data=f"gact:ttt:{idx}"))
            rows.append(row)
        rows.append([InlineKeyboardButton("❌ Cancel Game", callback_data="game:cancel")])
        return InlineKeyboardMarkup(rows)

    @staticmethod
    def _ttt_winner(b: List[str]) -> Optional[str]:
        wins = [
            (0, 1, 2), (3, 4, 5), (6, 7, 8),
            (0, 3, 6), (1, 4, 7), (2, 5, 8),
            (0, 4, 8), (2, 4, 6),
        ]
        for a, x, c in wins:
            if b[a] != " " and b[a] == b[x] == b[c]:
                return b[a]
        if " " not in b:
            return "DRAW"
        return None

    @staticmethod
    def _mpq_lobby_text(sess: Dict[str, Any]) -> str:
        players = sess["players"]
        plist = "\n".join(
            f"  {i+1}. <b>{safe_html(p['name'])}</b>"
            for i, p in enumerate(players.values())
        )
        return (
            f"👥 <b>MULTIPLAYER QUIZ ARENA</b>\n"
            f"Session ID: <code>{sess['id']}</code>\n"
            f"Participants: <b>{len(players)}/{sess['max_players']}</b>\n\n"
            f"<b>Joined Players:</b>\n{plist}\n\n"
            f"<i>Anyone in this chat can tap Join! Host taps Start when ready.</i>"
        )

    @staticmethod
    def _mpq_lobby_kb(sess_id: str) -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("➕ Join Quiz", callback_data=f"mpq:join:{sess_id}"),
                    InlineKeyboardButton("🚀 Start Match", callback_data=f"mpq:begin:{sess_id}"),
                ],
                [InlineKeyboardButton("❌ Cancel Lobby", callback_data=f"mpq:cancel:{sess_id}")],
            ]
        )

    @classmethod
    async def handle_callback(cls, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        query = update.callback_query
        user = update.effective_user
        chat = update.effective_chat
        data = query.data
        key = f"{chat.id}:{user.id}"

        if data == "game:cancel":
            ACTIVE_GAMES.pop(key, None)
            await query.edit_message_text(
                "❌ Game cancelled.", reply_markup=Keyboards.games_menu(), parse_mode=ParseMode.HTML
            )
            return

        if data.startswith("game:start:"):
            game_code = data.split(":")[2]
            await cls.launch_game(update, context, game_code)
            return

        if data.startswith("mpq:"):
            parts = data.split(":")
            action, sess_id = parts[1], parts[2]
            sess = MULTIPLAYER_SESSIONS.get(sess_id)
            if not sess:
                await query.answer("This multiplayer session has expired.", show_alert=True)
                return

            if action == "cancel":
                if user.id != sess["host_id"] and not await is_user_admin(chat, user.id):
                    await query.answer("Only the host or an admin can cancel this lobby.", show_alert=True)
                    return
                MULTIPLAYER_SESSIONS.pop(sess_id, None)
                await query.edit_message_text("❌ Multiplayer Quiz lobby closed.", reply_markup=Keyboards.games_menu())
                return

            if action == "join":
                if sess["status"] != "lobby":
                    await query.answer("Match already in progress!", show_alert=True)
                    return
                if user.id in sess["players"]:
                    await query.answer("You have already joined this lobby!", show_alert=True)
                    return
                if len(sess["players"]) >= sess["max_players"]:
                    await query.answer("Lobby is full!", show_alert=True)
                    return
                db.ensure_user(user)
                sess["players"][user.id] = {"name": user.first_name or "Player", "score": 0}
                await query.answer("✅ Joined the lobby!")
                await query.edit_message_text(
                    cls._mpq_lobby_text(sess),
                    reply_markup=cls._mpq_lobby_kb(sess_id),
                    parse_mode=ParseMode.HTML,
                )
                return

            if action == "begin":
                if user.id != sess["host_id"]:
                    await query.answer("Only the match host can start the quiz!", show_alert=True)
                    return
                sess["status"] = "playing"
                sess["q_index"] = 0
                await cls._send_mpq_question(query, sess)
                return

            if action == "ans":
                if user.id not in sess["players"]:
                    await query.answer("You are not a participant in this match!", show_alert=True)
                    return
                q_idx = int(parts[3])
                choice_idx = int(parts[4])
                if q_idx != sess["q_index"]:
                    await query.answer("This question has already closed.", show_alert=True)
                    return
                if user.id in sess["answered_current"]:
                    await query.answer("You already answered this question!", show_alert=True)
                    return

                sess["answered_current"].add(user.id)
                _, _, correct_idx = sess["questions"][q_idx]
                if choice_idx == correct_idx:
                    sess["players"][user.id]["score"] += 100
                    await query.answer("✅ Correct! +100 pts")
                else:
                    await query.answer("❌ Wrong answer!")

                if len(sess["answered_current"]) >= len(sess["players"]):
                    sess["q_index"] += 1
                    if sess["q_index"] >= len(sess["questions"]):
                        await cls._finish_mpq(query, sess)
                    else:
                        await cls._send_mpq_question(query, sess)
                else:
                    await cls._send_mpq_question(query, sess, refresh_only=True)
                return

            if action == "next":
                if user.id != sess["host_id"]:
                    await query.answer("Only the host can force the next question.", show_alert=True)
                    return
                sess["q_index"] += 1
                if sess["q_index"] >= len(sess["questions"]):
                    await cls._finish_mpq(query, sess)
                else:
                    await cls._send_mpq_question(query, sess)
                return

        state = ACTIVE_GAMES.get(key)
        if not state:
            await query.answer("No active game found. Start a new game!", show_alert=True)
            return

        parts = data.split(":")
        gtype = parts[1]
        val = parts[2]

        if gtype == "ng":
            guess = int(val)
            target = state["target"]
            state["attempts"] -= 1
            if guess == target:
                ACTIVE_GAMES.pop(key, None)
                coins, xp = record_game_result(user.id, "numberguess", "win", 100)
                await query.edit_message_text(
                    f"🎉 <b>JACKPOT! You guessed {target}!</b>\n\n"
                    f"💰 Reward: <b>+{coins} Coins</b> | ✨ <b>+{xp} XP</b>",
                    reply_markup=cls._post_game_kb("numberguess"),
                    parse_mode=ParseMode.HTML,
                )
            elif state["attempts"] <= 0:
                ACTIVE_GAMES.pop(key, None)
                record_game_result(user.id, "numberguess", "loss", 0)
                await query.edit_message_text(
                    f"💥 <b>Out of Attempts!</b>\nThe secret number was <b>{target}</b>.",
                    reply_markup=cls._post_game_kb("numberguess"),
                    parse_mode=ParseMode.HTML,
                )
            else:
                hint = "HIGHER ⬆️" if guess < target else "LOWER ⬇️"
                rows = []
                nums = list(range(1, 21))
                for i in range(0, 20, 5):
                    rows.append(
                        [InlineKeyboardButton(str(n), callback_data=f"gact:ng:{n}") for n in nums[i : i + 5]]
                    )
                rows.append([InlineKeyboardButton("❌ Cancel Game", callback_data="game:cancel")])
                await query.edit_message_text(
                    f"🔢 <b>NUMBER GUESS</b>\n\n"
                    f"Your guess: <b>{guess}</b> → Go <b>{hint}</b>!\n"
                    f"Remaining attempts: <b>{state['attempts']}</b>",
                    reply_markup=InlineKeyboardMarkup(rows),
                    parse_mode=ParseMode.HTML,
                )

        elif gtype == "rps":
            ACTIVE_GAMES.pop(key, None)
            bot_choice = random.choice(["rock", "paper", "scissors"])
            icons = {"rock": "🪨 Rock", "paper": "📄 Paper", "scissors": "✂️ Scissors"}
            wins_against = {"rock": "scissors", "paper": "rock", "scissors": "paper"}
            if val == bot_choice:
                coins, xp = record_game_result(user.id, "rps", "draw", 50)
                outcome = f"🤝 <b>DRAW!</b> (+{coins} Coins, +{xp} XP)"
            elif wins_against[val] == bot_choice:
                coins, xp = record_game_result(user.id, "rps", "win", 100)
                outcome = f"🏆 <b>YOU WIN!</b> (+{coins} Coins, +{xp} XP)"
            else:
                record_game_result(user.id, "rps", "loss", 0)
                outcome = "💀 <b>BMT AI WINS!</b>"
            await query.edit_message_text(
                f"✂️ <b>ROCK • PAPER • SCISSORS</b>\n\n"
                f"You: {icons[val]}\nAI: {icons[bot_choice]}\n\n{outcome}",
                reply_markup=cls._post_game_kb("rps"),
                parse_mode=ParseMode.HTML,
            )

        elif gtype == "dice":
            ACTIVE_GAMES.pop(key, None)
            u1, u2 = random.randint(1, 6), random.randint(1, 6)
            b1, b2 = random.randint(1, 6), random.randint(1, 6)
            usum, bsum = u1 + u2, b1 + b2
            if usum > bsum:
                coins, xp = record_game_result(user.id, "dice", "win", usum * 10)
                res = f"🏆 <b>VICTORY!</b> (+{coins} Coins, +{xp} XP)"
            elif usum == bsum:
                coins, xp = record_game_result(user.id, "dice", "draw", usum * 5)
                res = f"🤝 <b>TIE GAME!</b> (+{coins} Coins, +{xp} XP)"
            else:
                record_game_result(user.id, "dice", "loss", 0)
                res = "💀 <b>HOUSE WINS!</b>"
            await query.edit_message_text(
                f"🎲 <b>DICE CHALLENGE RESULTS</b>\n\n"
                f"Your Roll: 🎲 {u1} + 🎲 {u2} = <b>{usum}</b>\n"
                f"House Roll: 🎲 {b1} + 🎲 {b2} = <b>{bsum}</b>\n\n{res}",
                reply_markup=cls._post_game_kb("dice"),
                parse_mode=ParseMode.HTML,
            )

        elif gtype in ("quiz", "riddle"):
            ACTIVE_GAMES.pop(key, None)
            choice = int(val)
            if choice == state["correct"]:
                coins, xp = record_game_result(user.id, gtype, "win", 100)
                msg = f"🎉 <b>CORRECT!</b>\nAnswer: <b>{safe_html(state['answer'])}</b>\n\n💰 +{coins} Coins | ✨ +{xp} XP"
            else:
                record_game_result(user.id, gtype, "loss", 0)
                msg = f"❌ <b>INCORRECT!</b>\nThe right answer was: <b>{safe_html(state['answer'])}</b>"
            await query.edit_message_text(msg, reply_markup=cls._post_game_kb(gtype), parse_mode=ParseMode.HTML)

        elif gtype == "math":
            ACTIVE_GAMES.pop(key, None)
            chosen = int(val)
            if chosen == state["answer"]:
                coins, xp = record_game_result(user.id, "mathgame", "win", 100)
                msg = f"✅ <b>BRILLIANT!</b> Answer is <code>{state['answer']}</code>.\n\n💰 +{coins} Coins | ✨ +{xp} XP"
            else:
                record_game_result(user.id, "mathgame", "loss", 0)
                msg = f"❌ <b>WRONG!</b> Correct answer: <code>{state['answer']}</code>."
            await query.edit_message_text(msg, reply_markup=cls._post_game_kb("mathgame"), parse_mode=ParseMode.HTML)

        elif gtype == "scramble":
            ACTIVE_GAMES.pop(key, None)
            if val == state["word"]:
                coins, xp = record_game_result(user.id, "wordscramble", "win", 100)
                msg = f"🎉 <b>UNSCRAMBLED!</b> Word: <b>{val}</b>\n\n💰 +{coins} Coins | ✨ +{xp} XP"
            else:
                record_game_result(user.id, "wordscramble", "loss", 0)
                msg = f"❌ <b>INCORRECT!</b> The word was <b>{state['word']}</b>."
            await query.edit_message_text(msg, reply_markup=cls._post_game_kb("wordscramble"), parse_mode=ParseMode.HTML)

        elif gtype == "coin":
            ACTIVE_GAMES.pop(key, None)
            flip = random.choice(["Heads", "Tails"])
            if val == flip:
                coins, xp = record_game_result(user.id, "coinflip", "win", 100)
                msg = f"🪙 The coin landed on <b>{flip}</b>!\n🏆 <b>YOU WON!</b> (+{coins} Coins, +{xp} XP)"
            else:
                record_game_result(user.id, "coinflip", "loss", 0)
                msg = f"🪙 The coin landed on <b>{flip}</b>!\n💀 Better luck next toss."
            await query.edit_message_text(msg, reply_markup=cls._post_game_kb("coinflip"), parse_mode=ParseMode.HTML)

        elif gtype == "ttt":
            idx = int(val)
            board = state["board"]
            if board[idx] != " ":
                await query.answer("That cell is already occupied!", show_alert=True)
                return
            board[idx] = "X"
            winner = cls._ttt_winner(board)
            if not winner:
                empty = [i for i, cell in enumerate(board) if cell == " "]
                if empty:
                    board[random.choice(empty)] = "O"
                winner = cls._ttt_winner(board)

            if winner:
                ACTIVE_GAMES.pop(key, None)
                if winner == "X":
                    coins, xp = record_game_result(user.id, "tictactoe", "win", 150)
                    res = f"🏆 <b>YOU DEFEATED BMT AI!</b> (+{coins} Coins, +{xp} XP)"
                elif winner == "O":
                    record_game_result(user.id, "tictactoe", "loss", 0)
                    res = "💀 <b>BMT AI WINS!</b>"
                else:
                    coins, xp = record_game_result(user.id, "tictactoe", "draw", 50)
                    res = f"🤝 <b>DRAW MATCH!</b> (+{coins} Coins, +{xp} XP)"
                symbols = {"X": "❌", "O": "⭕", " ": "▫️"}
                grid = "\n".join(
                    "".join(symbols[board[r * 3 + c]] for c in range(3)) for r in range(3)
                )
                await query.edit_message_text(
                    f"⭕ <b>TIC-TAC-TOE FINISHED</b>\n\n{grid}\n\n{res}",
                    reply_markup=cls._post_game_kb("tictactoe"),
                    parse_mode=ParseMode.HTML,
                )
            else:
                await query.edit_message_text(
                    "⭕ <b>TIC-TAC-TOE (You ❌ vs AI ⭕)</b>\n\nYour turn:",
                    reply_markup=cls._ttt_keyboard(board),
                    parse_mode=ParseMode.HTML,
                )

    @classmethod
    async def _send_mpq_question(cls, query, sess: Dict[str, Any], refresh_only: bool = False) -> None:
        if not refresh_only:
            sess["answered_current"] = set()
        q_idx = sess["q_index"]
        q_text, options, _ = sess["questions"][q_idx]
        answered_count = len(sess["answered_current"])
        total_players = len(sess["players"])
        rows = [
            [InlineKeyboardButton(f"{chr(65+i)}. {opt}", callback_data=f"mpq:ans:{sess['id']}:{q_idx}:{i}")]
            for i, opt in enumerate(options)
        ]
        rows.append([InlineKeyboardButton("⏭ Force Next (Host)", callback_data=f"mpq:next:{sess['id']}")])
        text = (
            f"👥 <b>MULTIPLAYER QUIZ — Q{q_idx+1}/{len(sess['questions'])}</b>\n"
            f"Answered: <b>{answered_count}/{total_players}</b>\n\n"
            f"<b>{safe_html(q_text)}</b>"
        )
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(rows), parse_mode=ParseMode.HTML)

    @classmethod
    async def _finish_mpq(cls, query, sess: Dict[str, Any]) -> None:
        MULTIPLAYER_SESSIONS.pop(sess["id"], None)
        ranked = sorted(sess["players"].items(), key=lambda x: x[1]["score"], reverse=True)
        lines = []
        medals = ["🥇", "🥈", "🥉"]
        for idx, (uid, info) in enumerate(ranked):
            medal = medals[idx] if idx < 3 else f"#{idx+1}"
            if idx == 0 and info["score"] > 0:
                coins, xp = record_game_result(uid, "multiplayerquiz", "win", info["score"])
                bonus = f" (+{coins} Coins)"
            else:
                db.add_reward(uid, 25, 15, "mpq_participation")
                bonus = " (+25 Coins)"
            lines.append(f"{medal} <b>{safe_html(info['name'])}</b> — {info['score']} pts{bonus}")
        await query.edit_message_text(
            "🏆 <b>MULTIPLAYER QUIZ FINAL STANDINGS</b>\n\n" + "\n".join(lines),
            reply_markup=cls._post_game_kb("multiplayerquiz"),
            parse_mode=ParseMode.HTML,
        )


# ==============================================================================
# 8. COMMAND & CALLBACK HANDLERS
# ==============================================================================


@guard()
async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    udata = db.ensure_user(user)
    lang = udata.get("language", "en")
    is_owner = user.id == Config.OWNER_ID
    text = f"{t(lang, 'welcome_title')}\n\n{t(lang, 'welcome_body', name=safe_html(user.first_name))}"
    await update.effective_message.reply_text(
        text,
        reply_markup=Keyboards.main_menu(lang, is_owner),
        parse_mode=ParseMode.HTML,
    )


@guard()
async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    udata = db.ensure_user(update.effective_user)
    lang = udata.get("language", "en")
    await send_help_page(update, lang, page=1, edit=False)


async def send_help_page(update: Update, lang: str, page: int = 1, edit: bool = True) -> None:
    pages = {
        1: (
            "❓ <b>HELP & COMMANDS (Page 1/3 — AI & Economy)</b>\n\n"
            "<b>🤖 AI Suite:</b>\n"
            "• <code>/ai &lt;prompt&gt;</code> — Ask AI anything\n"
            "• <code>/image &lt;prompt&gt;</code> — Generate AI artwork\n"
            "• <code>/clearai</code> — Reset AI conversation memory\n\n"
            "<b>💰 Economy & Profile:</b>\n"
            "• <code>/balance</code> — Check wallet & level\n"
            "• <code>/daily</code> • <code>/weekly</code> • <code>/work</code> — Earn coins\n"
            "• <code>/pay @user &lt;amount&gt;</code> — Transfer coins\n"
            "• <code>/leaderboard</code> — Global rankings\n"
            "• <code>/profile</code> • <code>/level</code> • <code>/achievements</code>"
        ),
        2: (
            "❓ <b>HELP & COMMANDS (Page 2/3 — 10 Games)</b>\n\n"
            "• <code>/games</code> — Open Games Center\n"
            "• <code>/numberguess</code> — Crack secret number (1–20)\n"
            "• <code>/rps</code> — Rock Paper Scissors\n"
            "• <code>/dice</code> — High Roller Dice\n"
            "• <code>/quiz</code> — Trivia Challenge\n"
            "• <code>/mathgame</code> — Speed Math\n"
            "• <code>/wordscramble</code> — Word Unscramble\n"
            "• <code>/riddle</code> — Brain Riddles\n"
            "• <code>/coinflip</code> — Gold Coin Toss\n"
            "• <code>/tictactoe</code> — Tic-Tac-Toe vs AI\n"
            "• <code>/multiplayerquiz</code> — Group Live Quiz"
        ),
        3: (
            "❓ <b>HELP & COMMANDS (Page 3/3 — Group & Moderation)</b>\n\n"
            "<b>🛡 Group Config:</b>\n"
            "• <code>/welcome</code> • <code>/goodbye</code> • <code>/antilink</code>\n"
            "• <code>/antispam</code> • <code>/flood &lt;n&gt;</code> • <code>/filter</code> • <code>/unfilter</code>\n"
            "• <code>/rules</code> • <code>/setrules</code> • <code>/note</code> • <code>/get</code>\n"
            "• <code>/afk [reason]</code> • <code>/back</code> • <code>/report</code> • <code>/groupstats</code>\n\n"
            "<b>⚔️ Moderation:</b>\n"
            "• <code>/ban</code> • <code>/unban</code> • <code>/mute</code> • <code>/unmute</code> • <code>/kick</code>\n"
            "• <code>/warn</code> • <code>/warnings</code> • <code>/resetwarn</code> • <code>/purge</code>\n"
            "• <code>/pin</code> • <code>/unpin</code> • <code>/promote</code> • <code>/demote</code>\n"
            "• <code>/restrict</code> • <code>/unrestrict</code> • <code>/userinfo</code> • <code>/id</code> • <code>/adminlist</code>"
        ),
    }
    page = max(1, min(3, page))
    nav = []
    if page > 1:
        nav.append(InlineKeyboardButton("⬅️ Prev", callback_data=f"menu:help:{page-1}"))
    if page < 3:
        nav.append(InlineKeyboardButton("Next ➡️", callback_data=f"menu:help:{page+1}"))
    kb = InlineKeyboardMarkup([nav, [InlineKeyboardButton(t(lang, "btn_home"), callback_data="menu:home")]])
    if edit and update.callback_query:
        await update.callback_query.edit_message_text(pages[page], reply_markup=kb, parse_mode=ParseMode.HTML)
    else:
        await update.effective_message.reply_text(pages[page], reply_markup=kb, parse_mode=ParseMode.HTML)


@guard()
async def cmd_profile(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    udata = db.ensure_user(user)
    lang = udata.get("language", "en")
    with db.connect() as conn:
        ach_count = conn.execute(
            "SELECT COUNT(*) AS c FROM achievements WHERE user_id = ?", (user.id,)
        ).fetchone()["c"]
        wins = conn.execute(
            "SELECT COALESCE(SUM(wins), 0) AS w FROM game_scores WHERE user_id = ?", (user.id,)
        ).fetchone()["w"]
    text = (
        f"👤 <b>USER PROFILE</b>\n\n"
        f"◈ <b>Name:</b> {safe_html(user.full_name)}\n"
        f"◈ <b>ID:</b> <code>{user.id}</code>\n"
        f"◈ <b>Level:</b> {udata['level']} (✨ {udata['xp']} XP)\n"
        f"◈ <b>Wallet:</b> 💰 {udata['balance']:,} Coins\n"
        f"◈ <b>Game Wins:</b> 🏆 {wins}\n"
        f"◈ <b>Achievements:</b> 🏅 {ach_count}\n"
        f"◈ <b>AI Persona:</b> {udata['ai_persona'].title()}\n"
        f"◈ <b>Language:</b> {'বাংলা 🇧🇩' if lang == 'bn' else 'English 🇬🇧'}"
    )
    if update.callback_query:
        await update.callback_query.edit_message_text(
            text, reply_markup=Keyboards.back_home(lang), parse_mode=ParseMode.HTML
        )
    else:
        await update.effective_message.reply_text(
            text, reply_markup=Keyboards.back_home(lang), parse_mode=ParseMode.HTML
        )


@guard()
async def cmd_ai(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    udata = db.ensure_user(user)
    lang = udata.get("language", "en")
    prompt = " ".join(context.args).strip()
    if not prompt:
        context.user_data["awaiting_input"] = "ai_chat"
        await update.effective_message.reply_text(
            "🤖 <b>AI ASSISTANT</b>\n\nSend your question, code request, or topic now (or use <code>/ai your prompt</code>):",
            reply_markup=Keyboards.ai_menu(lang, udata["ai_persona"]),
            parse_mode=ParseMode.HTML,
        )
        return

    await update.effective_chat.send_action(ChatAction.TYPING)
    status_msg = await update.effective_message.reply_text("🤖 <i>Thinking...</i>", parse_mode=ParseMode.HTML)
    reply = await AIService.generate_text(user.id, prompt, udata["ai_persona"], lang)
    await status_msg.edit_text(
        f"🤖 <b>BMT ULTIMATE AI</b>\n\n{safe_html(reply)}",
        parse_mode=ParseMode.HTML,
    )


@guard()
async def cmd_clearai(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    with db.transaction() as conn:
        conn.execute("DELETE FROM ai_history WHERE user_id = ?", (update.effective_user.id,))
    await update.effective_message.reply_text(
        "🗑 Your AI conversation memory has been cleared.", parse_mode=ParseMode.HTML
    )


@guard()
async def cmd_image(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    db.ensure_user(user)
    rem = check_cooldown(user.id, "image_gen", 8.0)
    if rem > 0:
        await update.effective_message.reply_text(f"⏳ Please wait {rem}s before generating another image.")
        return

    prompt = " ".join(context.args).strip()
    if not prompt:
        context.user_data["awaiting_input"] = "image_gen"
        await update.effective_message.reply_text(
            "🎨 <b>AI IMAGE GENERATOR</b>\n\n"
            "Enter a descriptive prompt for the image you want to create (e.g., <code>/image golden futuristic city at sunset</code>):",
            parse_mode=ParseMode.HTML,
        )
        return

    await update.effective_chat.send_action(ChatAction.UPLOAD_PHOTO)
    status_msg = await update.effective_message.reply_text(
        "🎨 <i>Rendering your artwork in HD... Please wait.</i>", parse_mode=ParseMode.HTML
    )
    img_bytes, status = await AIService.generate_image(user.id, prompt)
    if not img_bytes:
        await status_msg.edit_text(status, parse_mode=ParseMode.HTML)
        return

    await status_msg.delete()
    bio = io.BytesIO(img_bytes)
    bio.name = "bmt_ai_art.png"
    await update.effective_message.reply_photo(
        photo=InputFile(bio),
        caption=f"🎨 <b>Prompt:</b> <i>{safe_html(prompt[:200])}</i>\n⚡ Powered by <b>BMT ULTIMATE AI</b>",
        parse_mode=ParseMode.HTML,
    )


@guard()
async def cmd_games(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = db.ensure_user(update.effective_user).get("language", "en")
    await update.effective_message.reply_text(
        "🎮 <b>BMT GAMES CENTER</b>\n\nChoose any of our 10 interactive games to win Coins & XP:",
        reply_markup=Keyboards.games_menu(lang),
        parse_mode=ParseMode.HTML,
    )


@guard()
async def cmd_numberguess(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await GameEngine.launch_game(update, context, "numberguess")


@guard()
async def cmd_rps(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await GameEngine.launch_game(update, context, "rps")


@guard()
async def cmd_dice(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await GameEngine.launch_game(update, context, "dice")


@guard()
async def cmd_quiz(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await GameEngine.launch_game(update, context, "quiz")


@guard()
async def cmd_mathgame(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await GameEngine.launch_game(update, context, "mathgame")


@guard()
async def cmd_wordscramble(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await GameEngine.launch_game(update, context, "wordscramble")


@guard()
async def cmd_riddle(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await GameEngine.launch_game(update, context, "riddle")


@guard()
async def cmd_coinflip(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await GameEngine.launch_game(update, context, "coinflip")


@guard()
async def cmd_tictactoe(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await GameEngine.launch_game(update, context, "tictactoe")


@guard(group_only=True)
async def cmd_multiplayerquiz(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await GameEngine.launch_game(update, context, "multiplayerquiz")


@guard()
async def cmd_balance(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    udata = db.ensure_user(update.effective_user)
    lang = udata.get("language", "en")
    await update.effective_message.reply_text(
        f"💰 <b>WALLET & RANKING</b>\n\n"
        f"◈ <b>Balance:</b> {udata['balance']:,} Coins\n"
        f"◈ <b>Level:</b> {udata['level']} (✨ {udata['xp']} XP)",
        reply_markup=Keyboards.economy_menu(lang),
        parse_mode=ParseMode.HTML,
    )


async def _claim_timed_reward(user_id: int, kind: str) -> str:
    now = datetime.now(timezone.utc)
    with db.connect() as conn:
        row = conn.execute("SELECT * FROM economy WHERE user_id = ?", (user_id,)).fetchone()
    if kind == "daily":
        last_str = row["last_daily"]
        cd = timedelta(hours=24)
        amount = int(db.get_setting("daily_reward", "250"))
        xp = 40
        col = "last_daily"
    elif kind == "weekly":
        last_str = row["last_weekly"]
        cd = timedelta(days=7)
        amount = int(db.get_setting("weekly_reward", "1500"))
        xp = 200
        col = "last_weekly"
    else:
        last_str = row["last_work"]
        cd = timedelta(hours=1)
        amount = random.randint(
            int(db.get_setting("work_min", "80")),
            int(db.get_setting("work_max", "220")),
        )
        xp = 25
        col = "last_work"

    if last_str:
        last_dt = datetime.fromisoformat(last_str)
        if now - last_dt < cd:
            rem = cd - (now - last_dt)
            hrs, rem_sec = divmod(int(rem.total_seconds()), 3600)
            mins = rem_sec // 60
            return f"⏳ Already claimed! Come back in <b>{hrs}h {mins}m</b>."

    with db.transaction() as conn:
        conn.execute(f"UPDATE economy SET {col} = ? WHERE user_id = ?", (now.isoformat(), user_id))
    new_bal, new_lvl, lvl_up = db.add_reward(user_id, amount, xp, kind)
    lvl_note = f"\n🎊 <b>LEVEL UP! You reached Level {new_lvl}!</b>" if lvl_up else ""
    return (
        f"✅ <b>{kind.title()} Reward Claimed!</b>\n"
        f"💰 Earned: <b>+{amount:,} Coins</b> | ✨ <b>+{xp} XP</b>\n"
        f"🏦 New Balance: <b>{new_bal:,} Coins</b>{lvl_note}"
    )


@guard()
async def cmd_daily(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = await _claim_timed_reward(update.effective_user.id, "daily")
    await update.effective_message.reply_text(msg, parse_mode=ParseMode.HTML)


@guard()
async def cmd_weekly(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = await _claim_timed_reward(update.effective_user.id, "weekly")
    await update.effective_message.reply_text(msg, parse_mode=ParseMode.HTML)


@guard()
async def cmd_work(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = await _claim_timed_reward(update.effective_user.id, "work")
    await update.effective_message.reply_text(msg, parse_mode=ParseMode.HTML)


@guard()
async def cmd_pay(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    sender = update.effective_user
    db.ensure_user(sender)
    target_user = None
    amount = 0

    if update.effective_message.reply_to_message and context.args:
        target_user = update.effective_message.reply_to_message.from_user
        try:
            amount = int(context.args[0])
        except ValueError:
            amount = 0
    elif len(context.args) >= 2:
        ident = context.args[0].lstrip("@")
        try:
            amount = int(context.args[1])
        except ValueError:
            amount = 0
        with db.connect() as conn:
            if ident.isdigit():
                row = conn.execute("SELECT * FROM users WHERE user_id = ?", (int(ident),)).fetchone()
            else:
                row = conn.execute(
                    "SELECT * FROM users WHERE LOWER(username) = LOWER(?)", (ident,)
                ).fetchone()
        if row:
            class _Stub:
                id = row["user_id"]
                username = row["username"]
                first_name = row["first_name"]
                last_name = row["last_name"]
                is_bot = False
            target_user = _Stub()

    if not target_user or target_user.is_bot or target_user.id == sender.id:
        await update.effective_message.reply_text(
            "⚠️ Usage: Reply to a user with <code>/pay 100</code> or use <code>/pay @username 100</code>.",
            parse_mode=ParseMode.HTML,
        )
        return

    if amount <= 0:
        await update.effective_message.reply_text("⚠️ Transfer amount must be greater than 0.")
        return

    db.ensure_user(target_user)
    now = datetime.now(timezone.utc).isoformat()
    with db.transaction() as conn:
        s_row = conn.execute("SELECT balance FROM economy WHERE user_id = ?", (sender.id,)).fetchone()
        if not s_row or s_row["balance"] < amount:
            await update.effective_message.reply_text("❌ Insufficient balance for this transfer.")
            return
        conn.execute("UPDATE economy SET balance = balance - ? WHERE user_id = ?", (amount, sender.id))
        conn.execute("UPDATE economy SET balance = balance + ? WHERE user_id = ?", (amount, target_user.id))
        conn.execute(
            "INSERT INTO transactions (from_user, to_user, amount, tx_type, note, created_at) VALUES (?, ?, ?, 'transfer', 'peer_transfer', ?)",
            (sender.id, target_user.id, amount, now),
        )

    await update.effective_message.reply_text(
        f"💸 <b>Transfer Complete!</b>\n"
        f"Sent <b>{amount:,} Coins</b> to <b>{safe_html(target_user.first_name)}</b>.",
        parse_mode=ParseMode.HTML,
    )


@guard()
async def cmd_leaderboard(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = db.ensure_user(update.effective_user).get("language", "en")
    with db.connect() as conn:
        rows = conn.execute(
            """
            SELECT u.first_name, e.balance, e.level, e.xp
            FROM economy e
            JOIN users u ON e.user_id = u.user_id
            JOIN user_settings us ON u.user_id = us.user_id
            WHERE u.is_banned = 0 AND us.privacy_public = 1
            ORDER BY e.balance DESC, e.xp DESC
            LIMIT 10
            """
        ).fetchall()
    medals = ["🥇", "🥈", "🥉"]
    lines = [
        f"{medals[i] if i < 3 else f'#{i+1}'} <b>{safe_html(r['first_name'] or 'User')}</b> — 💰 {r['balance']:,} | Lvl {r['level']}"
        for i, r in enumerate(rows)
    ]
    text = "🏆 <b>GLOBAL WEALTH & XP LEADERBOARD</b>\n\n" + ("\n".join(lines) or "No rankings yet.")
    if update.callback_query:
        await update.callback_query.edit_message_text(
            text, reply_markup=Keyboards.back_home(lang), parse_mode=ParseMode.HTML
        )
    else:
        await update.effective_message.reply_text(
            text, reply_markup=Keyboards.back_home(lang), parse_mode=ParseMode.HTML
        )


@guard()
async def cmd_achievements(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    uid = update.effective_user.id
    with db.connect() as conn:
        rows = conn.execute(
            "SELECT title, unlocked_at FROM achievements WHERE user_id = ? ORDER BY unlocked_at DESC",
            (uid,),
        ).fetchall()
    if not rows:
        text = "🏅 <b>ACHIEVEMENTS</b>\n\nNo achievements unlocked yet. Chat with AI, play games, and level up to earn badges!"
    else:
        items = "\n".join(f"• {safe_html(r['title'])}" for r in rows)
        text = f"🏅 <b>YOUR UNLOCKED ACHIEVEMENTS ({len(rows)})</b>\n\n{items}"
    if update.callback_query:
        await update.callback_query.edit_message_text(
            text, reply_markup=Keyboards.back_home(), parse_mode=ParseMode.HTML
        )
    else:
        await update.effective_message.reply_text(text, parse_mode=ParseMode.HTML)


@guard(group_only=True, admin_only=True)
async def cmd_toggle_group_setting(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    cmd = update.effective_message.text.split()[0].lstrip("/").split("@")[0].lower()
    chat = update.effective_chat
    db.ensure_group(chat)
    col_map = {
        "welcome": ("welcome_enabled", "Welcome Messages"),
        "goodbye": ("goodbye_enabled", "Goodbye Messages"),
        "antilink": ("antilink", "Anti-Link Protection"),
        "antispam": ("antispam", "Anti-Spam Shield"),
    }
    col, label = col_map[cmd]
    with db.connect() as conn:
        cur_val = conn.execute(
            f"SELECT {col} FROM group_settings WHERE chat_id = ?", (chat.id,)
        ).fetchone()[col]
    new_val = 0 if cur_val else 1
    with db.transaction() as conn:
        conn.execute(f"UPDATE group_settings SET {col} = ? WHERE chat_id = ?", (new_val, chat.id))
    state_str = "✅ ENABLED" if new_val else "❌ DISABLED"
    await update.effective_message.reply_text(
        f"🛡 <b>{label}</b> is now <b>{state_str}</b> for this group.", parse_mode=ParseMode.HTML
    )


@guard(group_only=True, admin_only=True)
async def cmd_flood(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat = update.effective_chat
    if not context.args or not context.args[0].isdigit():
        await update.effective_message.reply_text(
            "Usage: <code>/flood 5</code> (max messages per 5s, or <code>0</code> to disable).",
            parse_mode=ParseMode.HTML,
        )
        return
    limit = max(0, min(30, int(context.args[0])))
    with db.transaction() as conn:
        conn.execute("UPDATE group_settings SET flood_limit = ? WHERE chat_id = ?", (limit, chat.id))
    msg = f"🌊 Flood limit set to <b>{limit} messages / 5s</b>." if limit else "🌊 Flood protection disabled."
    await update.effective_message.reply_text(msg, parse_mode=ParseMode.HTML)


@guard(group_only=True, admin_only=True)
async def cmd_filter(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if len(context.args) < 2:
        await update.effective_message.reply_text(
            "Usage: <code>/filter &lt;keyword&gt; &lt;auto reply&gt;</code>", parse_mode=ParseMode.HTML
        )
        return
    kw = context.args[0].lower()
    reply_txt = " ".join(context.args[1:])
    with db.transaction() as conn:
        conn.execute(
            "INSERT INTO filters (chat_id, keyword, reply_text) VALUES (?, ?, ?) "
            "ON CONFLICT(chat_id, keyword) DO UPDATE SET reply_text = excluded.reply_text",
            (update.effective_chat.id, kw, reply_txt),
        )
    await update.effective_message.reply_text(
        f"✅ Filter added for keyword <code>{safe_html(kw)}</code>.", parse_mode=ParseMode.HTML
    )


@guard(group_only=True, admin_only=True)
async def cmd_unfilter(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        await update.effective_message.reply_text("Usage: <code>/unfilter &lt;keyword&gt;</code>", parse_mode=ParseMode.HTML)
        return
    kw = context.args[0].lower()
    with db.transaction() as conn:
        conn.execute(
            "DELETE FROM filters WHERE chat_id = ? AND keyword = ?", (update.effective_chat.id, kw)
        )
    await update.effective_message.reply_text(
        f"🗑 Removed filter <code>{safe_html(kw)}</code>.", parse_mode=ParseMode.HTML
    )


@guard(group_only=True)
async def cmd_rules(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    gdata = db.ensure_group(update.effective_chat)
    await update.effective_message.reply_text(
        f"📜 <b>GROUP RULES — {safe_html(update.effective_chat.title)}</b>\n\n{safe_html(gdata['rules_text'])}",
        parse_mode=ParseMode.HTML,
    )


@guard(group_only=True, admin_only=True)
async def cmd_setrules(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    rules = " ".join(context.args).strip()
    if not rules:
        await update.effective_message.reply_text("Usage: <code>/setrules &lt;your group rules&gt;</code>", parse_mode=ParseMode.HTML)
        return
    with db.transaction() as conn:
        conn.execute(
            "UPDATE group_settings SET rules_text = ? WHERE chat_id = ?",
            (rules, update.effective_chat.id),
        )
    await update.effective_message.reply_text("✅ Group rules updated successfully.")


@guard(group_only=True, admin_only=True)
async def cmd_note(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if len(context.args) < 2:
        await update.effective_message.reply_text("Usage: <code>/note &lt;name&gt; &lt;content&gt;</code>", parse_mode=ParseMode.HTML)
        return
    name = context.args[0].lower()
    content = " ".join(context.args[1:])
    with db.transaction() as conn:
        conn.execute(
            "INSERT INTO notes (chat_id, note_name, content, created_by) VALUES (?, ?, ?, ?) "
            "ON CONFLICT(chat_id, note_name) DO UPDATE SET content = excluded.content",
            (update.effective_chat.id, name, content, update.effective_user.id),
        )
    await update.effective_message.reply_text(f"📝 Note <code>{safe_html(name)}</code> saved.", parse_mode=ParseMode.HTML)


@guard(group_only=True)
async def cmd_get_note(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        with db.connect() as conn:
            rows = conn.execute(
                "SELECT note_name FROM notes WHERE chat_id = ?", (update.effective_chat.id,)
            ).fetchall()
        names = ", ".join(f"<code>{safe_html(r['note_name'])}</code>" for r in rows) or "None"
        await update.effective_message.reply_text(
            f"📝 Saved Notes: {names}\nUse <code>/get &lt;name&gt;</code> to view.", parse_mode=ParseMode.HTML
        )
        return
    name = context.args[0].lower()
    with db.connect() as conn:
        row = conn.execute(
            "SELECT content FROM notes WHERE chat_id = ? AND note_name = ?",
            (update.effective_chat.id, name),
        ).fetchone()
    if not row:
        await update.effective_message.reply_text("❌ Note not found.")
        return
    await update.effective_message.reply_text(
        f"📝 <b>{safe_html(name)}</b>\n\n{safe_html(row['content'])}", parse_mode=ParseMode.HTML
    )


@guard()
async def cmd_afk(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    reason = " ".join(context.args).strip() or "Away from keyboard"
    now = datetime.now(timezone.utc).isoformat()
    with db.transaction() as conn:
        conn.execute(
            "UPDATE users SET afk_reason = ?, afk_since = ? WHERE user_id = ?",
            (reason, now, update.effective_user.id),
        )
    await update.effective_message.reply_text(
        f"💤 <b>{safe_html(update.effective_user.first_name)}</b> is now AFK: <i>{safe_html(reason)}</i>",
        parse_mode=ParseMode.HTML,
    )


@guard()
async def cmd_back(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    with db.transaction() as conn:
        conn.execute(
            "UPDATE users SET afk_reason = NULL, afk_since = NULL WHERE user_id = ?",
            (update.effective_user.id,),
        )
    await update.effective_message.reply_text(
        f"👋 Welcome back, <b>{safe_html(update.effective_user.first_name)}</b>! Your AFK status is cleared.",
        parse_mode=ParseMode.HTML,
    )


@guard(group_only=True)
async def cmd_report(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.effective_message.reply_to_message:
        await update.effective_message.reply_text("⚠️ Reply to the offending message with <code>/report [reason]</code>.", parse_mode=ParseMode.HTML)
        return
    target = update.effective_message.reply_to_message.from_user
    reason = " ".join(context.args).strip() or "No reason specified"
    admins = await update.effective_chat.get_administrators()
    mentions = " ".join(
        f"<a href='tg://user?id={a.user.id}'>\u2060</a>" for a in admins if not a.user.is_bot
    )
    await update.effective_message.reply_text(
        f"🚨 <b>REPORT SUBMITTED</b>{mentions}\n"
        f"Reported User: <b>{safe_html(target.first_name)}</b> (<code>{target.id}</code>)\n"
        f"Reason: <i>{safe_html(reason)}</i>",
        parse_mode=ParseMode.HTML,
    )


@guard(group_only=True)
async def cmd_groupstats(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat = update.effective_chat
    gdata = db.ensure_group(chat)
    members = await chat.get_member_count()
    with db.connect() as conn:
        warns = conn.execute("SELECT COUNT(*) AS c FROM warnings WHERE chat_id = ?", (chat.id,)).fetchone()["c"]
        logs = conn.execute("SELECT COUNT(*) AS c FROM moderation_logs WHERE chat_id = ?", (chat.id,)).fetchone()["c"]
    await update.effective_message.reply_text(
        f"📊 <b>GROUP STATISTICS</b>\n\n"
        f"◈ <b>Group:</b> {safe_html(chat.title)}\n"
        f"◈ <b>Chat ID:</b> <code>{chat.id}</code>\n"
        f"◈ <b>Members:</b> {members}\n"
        f"◈ <b>Welcome:</b> {'ON' if gdata['welcome_enabled'] else 'OFF'} | <b>Goodbye:</b> {'ON' if gdata['goodbye_enabled'] else 'OFF'}\n"
        f"◈ <b>Anti-Link:</b> {'ON' if gdata['antilink'] else 'OFF'} | <b>Anti-Spam:</b> {'ON' if gdata['antispam'] else 'OFF'}\n"
        f"◈ <b>Flood Limit:</b> {gdata['flood_limit'] or 'OFF'}\n"
        f"◈ <b>Active Warnings:</b> {warns} | <b>Mod Actions:</b> {logs}",
        parse_mode=ParseMode.HTML,
    )


def _log_mod(chat_id: int, target_id: int, admin_id: int, action: str, reason: str = "") -> None:
    now = datetime.now(timezone.utc).isoformat()
    with db.transaction() as conn:
        conn.execute(
            "INSERT INTO moderation_logs (chat_id, target_id, admin_id, action, reason, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (chat_id, target_id, admin_id, action, reason, now),
        )


def _resolve_target(update: Update, context: ContextTypes.DEFAULT_TYPE) -> Tuple[Optional[int], str, str]:
    msg = update.effective_message
    if msg.reply_to_message and msg.reply_to_message.from_user:
        u = msg.reply_to_message.from_user
        reason = " ".join(context.args).strip()
        return u.id, u.first_name or "User", reason
    if context.args and context.args[0].isdigit():
        uid = int(context.args[0])
        reason = " ".join(context.args[1:]).strip()
        return uid, str(uid), reason
    return None, "", ""


@guard(group_only=True, admin_only=True)
async def cmd_ban(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat = update.effective_chat
    bot_member = await get_bot_member(chat, context.bot.id)
    if not bot_member or not getattr(bot_member, "can_restrict_members", False):
        await update.effective_message.reply_text(t("en", "bot_admin_req"))
        return

    target_id, target_name, reason = _resolve_target(update, context)
    if not target_id:
        await update.effective_message.reply_text("⚠️ Reply to a user or pass their numeric ID: <code>/ban &lt;id&gt; [reason]</code>", parse_mode=ParseMode.HTML)
        return
    if is_protected_target(chat.id, target_id, context.bot.id) or await is_user_admin(chat, target_id):
        await update.effective_message.reply_text("🛡 Cannot ban an administrator or protected user.")
        return

    kb = InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("✅ Confirm Ban", callback_data=f"mod:ban:{target_id}"),
                InlineKeyboardButton("❌ Cancel", callback_data="mod:cancel"),
            ]
        ]
    )
    context.chat_data[f"mod_reason_{target_id}"] = reason
    await update.effective_message.reply_text(
        f"⚠️ Confirm banning <b>{safe_html(target_name)}</b> (<code>{target_id}</code>)?",
        reply_markup=kb,
        parse_mode=ParseMode.HTML,
    )


@guard(group_only=True, admin_only=True)
async def cmd_unban(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat = update.effective_chat
    bot_member = await get_bot_member(chat, context.bot.id)
    if not bot_member or not getattr(bot_member, "can_restrict_members", False):
        await update.effective_message.reply_text(t("en", "bot_admin_req"))
        return
    target_id, target_name, _ = _resolve_target(update, context)
    if not target_id:
        await update.effective_message.reply_text("⚠️ Reply to a user or provide their user ID.")
        return
    await chat.unban_member(target_id, only_if_banned=True)
    _log_mod(chat.id, target_id, update.effective_user.id, "unban")
    await update.effective_message.reply_text(f"✅ Unbanned <b>{safe_html(target_name)}</b>.", parse_mode=ParseMode.HTML)


@guard(group_only=True, admin_only=True)
async def cmd_mute(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat = update.effective_chat
    bot_member = await get_bot_member(chat, context.bot.id)
    if not bot_member or not getattr(bot_member, "can_restrict_members", False):
        await update.effective_message.reply_text(t("en", "bot_admin_req"))
        return
    target_id, target_name, reason = _resolve_target(update, context)
    if not target_id or is_protected_target(chat.id, target_id, context.bot.id) or await is_user_admin(chat, target_id):
        await update.effective_message.reply_text("⚠️ Reply to a non-admin user to mute them.")
        return
    await chat.restrict_member(target_id, permissions=ChatPermissions(can_send_messages=False))
    _log_mod(chat.id, target_id, update.effective_user.id, "mute", reason)
    await update.effective_message.reply_text(
        f"🔇 Muted <b>{safe_html(target_name)}</b>. {safe_html(reason)}", parse_mode=ParseMode.HTML
    )


@guard(group_only=True, admin_only=True)
async def cmd_unmute(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat = update.effective_chat
    bot_member = await get_bot_member(chat, context.bot.id)
    if not bot_member or not getattr(bot_member, "can_restrict_members", False):
        await update.effective_message.reply_text(t("en", "bot_admin_req"))
        return
    target_id, target_name, _ = _resolve_target(update, context)
    if not target_id:
        await update.effective_message.reply_text("⚠️ Reply to a user or provide their ID.")
        return
    perms = chat.permissions or ChatPermissions(
        can_send_messages=True, can_send_audios=True, can_send_documents=True,
        can_send_photos=True, can_send_videos=True, can_send_other_messages=True,
    )
    await chat.restrict_member(target_id, permissions=perms)
    _log_mod(chat.id, target_id, update.effective_user.id, "unmute")
    await update.effective_message.reply_text(f"🔊 Unmuted <b>{safe_html(target_name)}</b>.", parse_mode=ParseMode.HTML)


@guard(group_only=True, admin_only=True)
async def cmd_kick(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat = update.effective_chat
    bot_member = await get_bot_member(chat, context.bot.id)
    if not bot_member or not getattr(bot_member, "can_restrict_members", False):
        await update.effective_message.reply_text(t("en", "bot_admin_req"))
        return
    target_id, target_name, reason = _resolve_target(update, context)
    if not target_id or is_protected_target(chat.id, target_id, context.bot.id) or await is_user_admin(chat, target_id):
        await update.effective_message.reply_text("⚠️ Reply to a non-admin user to kick them.")
        return
    await chat.ban_member(target_id)
    await chat.unban_member(target_id)
    _log_mod(chat.id, target_id, update.effective_user.id, "kick", reason)
    await update.effective_message.reply_text(f"👢 Kicked <b>{safe_html(target_name)}</b>.", parse_mode=ParseMode.HTML)


@guard(group_only=True, admin_only=True)
async def cmd_warn(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat = update.effective_chat
    target_id, target_name, reason = _resolve_target(update, context)
    if not target_id or is_protected_target(chat.id, target_id, context.bot.id) or await is_user_admin(chat, target_id):
        await update.effective_message.reply_text("⚠️ Reply to a non-admin user to issue a warning.")
        return
    now = datetime.now(timezone.utc).isoformat()
    with db.transaction() as conn:
        conn.execute(
            "INSERT INTO warnings (chat_id, user_id, admin_id, reason, created_at) VALUES (?, ?, ?, ?, ?)",
            (chat.id, target_id, update.effective_user.id, reason or "Rule violation", now),
        )
        count = conn.execute(
            "SELECT COUNT(*) AS c FROM warnings WHERE chat_id = ? AND user_id = ?",
            (chat.id, target_id),
        ).fetchone()["c"]
    _log_mod(chat.id, target_id, update.effective_user.id, "warn", reason)
    if count >= 3:
        bot_member = await get_bot_member(chat, context.bot.id)
        if bot_member and getattr(bot_member, "can_restrict_members", False):
            await chat.restrict_member(target_id, permissions=ChatPermissions(can_send_messages=False))
            await update.effective_message.reply_text(
                f"⚠️ <b>{safe_html(target_name)}</b> reached <b>3/3 warnings</b> and has been muted!",
                parse_mode=ParseMode.HTML,
            )
            return
    await update.effective_message.reply_text(
        f"⚠️ Warned <b>{safe_html(target_name)}</b> (<b>{count}/3</b>).\nReason: <i>{safe_html(reason or 'Rule violation')}</i>",
        parse_mode=ParseMode.HTML,
    )


@guard(group_only=True)
async def cmd_warnings(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    target_id, target_name, _ = _resolve_target(update, context)
    if not target_id:
        target_id = update.effective_user.id
        target_name = update.effective_user.first_name
    with db.connect() as conn:
        rows = conn.execute(
            "SELECT reason, created_at FROM warnings WHERE chat_id = ? AND user_id = ?",
            (update.effective_chat.id, target_id),
        ).fetchall()
    if not rows:
        await update.effective_message.reply_text(f"✅ <b>{safe_html(target_name)}</b> has 0 warnings.", parse_mode=ParseMode.HTML)
        return
    lines = "\n".join(f"{i+1}. {safe_html(r['reason'])}" for i, r in enumerate(rows))
    await update.effective_message.reply_text(
        f"⚠️ <b>Warnings for {safe_html(target_name)} ({len(rows)}/3):</b>\n{lines}",
        parse_mode=ParseMode.HTML,
    )


@guard(group_only=True, admin_only=True)
async def cmd_resetwarn(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    target_id, target_name, _ = _resolve_target(update, context)
    if not target_id:
        await update.effective_message.reply_text("⚠️ Reply to a user or specify their user ID.")
        return
    with db.transaction() as conn:
        conn.execute(
            "DELETE FROM warnings WHERE chat_id = ? AND user_id = ?",
            (update.effective_chat.id, target_id),
        )
    _log_mod(update.effective_chat.id, target_id, update.effective_user.id, "resetwarn")
    await update.effective_message.reply_text(f"✅ Reset all warnings for <b>{safe_html(target_name)}</b>.", parse_mode=ParseMode.HTML)


@guard(group_only=True, admin_only=True)
async def cmd_purge(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat = update.effective_chat
    msg = update.effective_message
    bot_member = await get_bot_member(chat, context.bot.id)
    if not bot_member or not getattr(bot_member, "can_delete_messages", False):
        await msg.reply_text(t("en", "bot_admin_req"))
        return
    if not msg.reply_to_message:
        await msg.reply_text("⚠️ Reply to the starting message to purge up to the current message.")
        return
    start_id = msg.reply_to_message.message_id
    end_id = msg.message_id
    ids = list(range(start_id, end_id + 1))[-100:]
    try:
        await context.bot.delete_messages(chat.id, ids)
    except TelegramError:
        for mid in ids:
            try:
                await context.bot.delete_message(chat.id, mid)
            except TelegramError:
                pass
    note = await chat.send_message(f"🧹 Purged <b>{len(ids)}</b> messages.", parse_mode=ParseMode.HTML)
    await asyncio.sleep(4)
    try:
        await note.delete()
    except TelegramError:
        pass


@guard(group_only=True, admin_only=True)
async def cmd_pin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat = update.effective_chat
    msg = update.effective_message
    bot_member = await get_bot_member(chat, context.bot.id)
    if not bot_member or not getattr(bot_member, "can_pin_messages", False):
        await msg.reply_text(t("en", "bot_admin_req"))
        return
    if not msg.reply_to_message:
        await msg.reply_text("⚠️ Reply to the message you want to pin.")
        return
    await msg.reply_to_message.pin(disable_notification=True)
    await msg.reply_text("📌 Message pinned.")


@guard(group_only=True, admin_only=True)
async def cmd_unpin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat = update.effective_chat
    msg = update.effective_message
    bot_member = await get_bot_member(chat, context.bot.id)
    if not bot_member or not getattr(bot_member, "can_pin_messages", False):
        await msg.reply_text(t("en", "bot_admin_req"))
        return
    if msg.reply_to_message:
        await msg.reply_to_message.unpin()
    else:
        await chat.unpin_message()
    await msg.reply_text("📍 Message unpinned.")


@guard(group_only=True, admin_only=True)
async def cmd_promote(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat = update.effective_chat
    bot_member = await get_bot_member(chat, context.bot.id)
    if not bot_member or not getattr(bot_member, "can_promote_members", False):
        await update.effective_message.reply_text(t("en", "bot_admin_req"))
        return
    target_id, target_name, _ = _resolve_target(update, context)
    if not target_id:
        await update.effective_message.reply_text("⚠️ Reply to a user or provide their ID.")
        return
    await chat.promote_member(
        target_id,
        can_manage_chat=True,
        can_delete_messages=True,
        can_restrict_members=True,
        can_pin_messages=True,
        can_invite_users=True,
    )
    _log_mod(chat.id, target_id, update.effective_user.id, "promote")
    await update.effective_message.reply_text(f"⬆️ Promoted <b>{safe_html(target_name)}</b> to Moderator.", parse_mode=ParseMode.HTML)


@guard(group_only=True, admin_only=True)
async def cmd_demote(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat = update.effective_chat
    bot_member = await get_bot_member(chat, context.bot.id)
    if not bot_member or not getattr(bot_member, "can_promote_members", False):
        await update.effective_message.reply_text(t("en", "bot_admin_req"))
        return
    target_id, target_name, _ = _resolve_target(update, context)
    if not target_id:
        await update.effective_message.reply_text("⚠️ Reply to a user or provide their ID.")
        return
    await chat.promote_member(
        target_id,
        can_manage_chat=False,
        can_delete_messages=False,
        can_restrict_members=False,
        can_pin_messages=False,
        can_invite_users=False,
    )
    _log_mod(chat.id, target_id, update.effective_user.id, "demote")
    await update.effective_message.reply_text(f"⬇️ Demoted <b>{safe_html(target_name)}</b>.", parse_mode=ParseMode.HTML)


@guard(group_only=True, admin_only=True)
async def cmd_restrict(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat = update.effective_chat
    bot_member = await get_bot_member(chat, context.bot.id)
    if not bot_member or not getattr(bot_member, "can_restrict_members", False):
        await update.effective_message.reply_text(t("en", "bot_admin_req"))
        return
    target_id, target_name, _ = _resolve_target(update, context)
    if not target_id or is_protected_target(chat.id, target_id, context.bot.id):
        await update.effective_message.reply_text("⚠️ Reply to a valid member to restrict media/links.")
        return
    await chat.restrict_member(
        target_id,
        permissions=ChatPermissions(can_send_messages=True, can_send_photos=False, can_send_videos=False, can_add_web_page_previews=False),
    )
    _log_mod(chat.id, target_id, update.effective_user.id, "restrict")
    await update.effective_message.reply_text(f"🔒 Restricted media & links for <b>{safe_html(target_name)}</b>.", parse_mode=ParseMode.HTML)


@guard(group_only=True, admin_only=True)
async def cmd_unrestrict(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await cmd_unmute(update, context)


@guard()
async def cmd_userinfo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.effective_message
    target = msg.reply_to_message.from_user if msg.reply_to_message else update.effective_user
    udata = db.ensure_user(target)
    await msg.reply_text(
        f"🪪 <b>USER IDENTITY CARD</b>\n\n"
        f"◈ <b>Name:</b> {safe_html(target.full_name)}\n"
        f"◈ <b>Username:</b> @{safe_html(target.username or 'none')}\n"
        f"◈ <b>User ID:</b> <code>{target.id}</code>\n"
        f"◈ <b>Bot Account:</b> {'Yes' if target.is_bot else 'No'}\n"
        f"◈ <b>Bot Level:</b> {udata.get('level', 1)} | 💰 {udata.get('balance', 0):,}",
        parse_mode=ParseMode.HTML,
    )


@guard()
async def cmd_id(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat = update.effective_chat
    user = update.effective_user
    reply = update.effective_message.reply_to_message
    extra = f"\n◈ <b>Replied User ID:</b> <code>{reply.from_user.id}</code>" if reply and reply.from_user else ""
    await update.effective_message.reply_text(
        f"🆔 <b>IDENTIFIERS</b>\n"
        f"◈ <b>Your ID:</b> <code>{user.id}</code>\n"
        f"◈ <b>Chat ID:</b> <code>{chat.id}</code>{extra}",
        parse_mode=ParseMode.HTML,
    )


@guard(group_only=True)
async def cmd_adminlist(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    admins = await update.effective_chat.get_administrators()
    lines = []
    for a in admins:
        badge = "👑" if a.status == ChatMember.OWNER else "🛡"
        lines.append(f"{badge} <b>{safe_html(a.user.full_name)}</b> (<code>{a.user.id}</code>)")
    await update.effective_message.reply_text(
        f"🛡 <b>ADMINISTRATORS ({len(lines)})</b>\n\n" + "\n".join(lines),
        parse_mode=ParseMode.HTML,
    )


@guard(owner_only=True)
async def cmd_admin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(
        "👑 <b>BMT ULTIMATE AI — OWNER CONTROL PANEL</b>\n\n"
        "Full system telemetry, feature toggles, user moderation, and global broadcast controls:",
        reply_markup=Keyboards.admin_menu(),
        parse_mode=ParseMode.HTML,
    )


@guard()
async def unified_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    user = update.effective_user
    chat = update.effective_chat
    data = query.data
    udata = db.ensure_user(user)
    lang = udata.get("language", "en")
    is_owner = user.id == Config.OWNER_ID

    if data.startswith(("game:", "gact:", "mpq:")):
        await GameEngine.handle_callback(update, context)
        return

    if data == "menu:home":
        context.user_data.pop("awaiting_input", None)
        text = f"{t(lang, 'welcome_title')}\n\n{t(lang, 'welcome_body', name=safe_html(user.first_name))}"
        await query.edit_message_text(
            text, reply_markup=Keyboards.main_menu(lang, is_owner), parse_mode=ParseMode.HTML
        )
        return

    if data == "menu:ai":
        await query.edit_message_text(
            f"🤖 <b>AI ASSISTANT STUDIO</b>\n\n"
            f"Active Persona: <b>{udata['ai_persona'].title()}</b>\n"
            f"Use <code>/ai &lt;question&gt;</code> anytime, or select an option below:",
            reply_markup=Keyboards.ai_menu(lang, udata["ai_persona"]),
            parse_mode=ParseMode.HTML,
        )
        return

    if data == "menu:image":
        context.user_data["awaiting_input"] = "image_gen"
        await query.edit_message_text(
            "🎨 <b>AI IMAGE GENERATOR</b>\n\n"
            "Send your image description right now in chat, or use <code>/image &lt;prompt&gt;</code>.",
            reply_markup=Keyboards.back_home(lang),
            parse_mode=ParseMode.HTML,
        )
        return

    if data == "menu:games":
        await query.edit_message_text(
            "🎮 <b>BMT GAMES CENTER</b>\n\nSelect any of our 10 games below:",
            reply_markup=Keyboards.games_menu(lang),
            parse_mode=ParseMode.HTML,
        )
        return

    if data == "menu:group":
        await query.edit_message_text(
            "🛡 <b>GROUP MANAGEMENT & MODERATION</b>\n\n"
            "Add BMT ULTIMATE AI to any Telegram group and promote it to Admin to unlock:\n"
            "• Welcome & Goodbye automation\n"
            "• Anti-Link, Anti-Spam & Flood protection\n"
            "• Custom Word Filters & Group Notes\n"
            "• Warnings (3-strike auto-mute), Ban, Kick, Purge & Pin\n\n"
            "Use <code>/groupstats</code> inside your group to inspect live settings.",
            reply_markup=Keyboards.back_home(lang),
            parse_mode=ParseMode.HTML,
        )
        return

    if data == "menu:economy":
        await query.edit_message_text(
            f"💰 <b>VIRTUAL ECONOMY HUB</b>\n\n"
            f"Your Balance: <b>{udata['balance']:,} Coins</b> | Level <b>{udata['level']}</b>\n"
            f"Claim rewards, work shifts, or transfer coins with <code>/pay</code>:",
            reply_markup=Keyboards.economy_menu(lang),
            parse_mode=ParseMode.HTML,
        )
        return

    if data == "menu:leaderboard":
        await cmd_leaderboard(update, context)
        return

    if data == "menu:profile":
        await cmd_profile(update, context)
        return

    if data == "menu:stats":
        with db.connect() as conn:
            u_cnt = conn.execute("SELECT COUNT(*) AS c FROM users").fetchone()["c"]
            g_cnt = conn.execute("SELECT COUNT(*) AS c FROM groups WHERE is_active = 1").fetchone()["c"]
            tx_cnt = conn.execute("SELECT COUNT(*) AS c FROM transactions").fetchone()["c"]
        await query.edit_message_text(
            f"📊 <b>GLOBAL SYSTEM STATISTICS</b>\n\n"
            f"◈ <b>Registered Users:</b> {u_cnt:,}\n"
            f"◈ <b>Active Groups:</b> {g_cnt:,}\n"
            f"◈ <b>Economy Transactions:</b> {tx_cnt:,}\n"
            f"◈ <b>Active Arcade Sessions:</b> {len(ACTIVE_GAMES) + len(MULTIPLAYER_SESSIONS)}",
            reply_markup=Keyboards.back_home(lang),
            parse_mode=ParseMode.HTML,
        )
        return

    if data == "menu:lang":
        kb = InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("🇬🇧 English", callback_data="setlang:en"),
                    InlineKeyboardButton("🇧🇩 বাংলা (Bangla)", callback_data="setlang:bn"),
                ],
                [InlineKeyboardButton(t(lang, "btn_home"), callback_data="menu:home")],
            ]
        )
        await query.edit_message_text(
            "🌐 <b>LANGUAGE SETTINGS / ভাষা নির্বাচন</b>\n\nSelect your preferred interface language:",
            reply_markup=kb,
            parse_mode=ParseMode.HTML,
        )
        return

    if data.startswith("setlang:"):
        new_lang = data.split(":")[1]
        if new_lang in ("en", "bn"):
            with db.transaction() as conn:
                conn.execute(
                    "UPDATE user_settings SET language = ? WHERE user_id = ?", (new_lang, user.id)
                )
            await query.answer("Language updated!")
            await query.edit_message_text(
                t(new_lang, "lang_updated"),
                reply_markup=Keyboards.main_menu(new_lang, is_owner),
                parse_mode=ParseMode.HTML,
            )
        return

    if data == "menu:settings":
        notif = "ON 🔔" if udata["notifications"] else "OFF 🔕"
        priv = "Public 🌍" if udata["privacy_public"] else "Private 🔒"
        kb = InlineKeyboardMarkup(
            [
                [InlineKeyboardButton(f"Notifications: {notif}", callback_data="uset:toggle:notifications")],
                [InlineKeyboardButton(f"Leaderboard Privacy: {priv}", callback_data="uset:toggle:privacy_public")],
                [InlineKeyboardButton("🌐 Change Language", callback_data="menu:lang")],
                [InlineKeyboardButton(t(lang, "btn_home"), callback_data="menu:home")],
            ]
        )
        await query.edit_message_text(
            "⚙ <b>PERSONAL SETTINGS</b>\n\nCustomize your privacy and notification preferences:",
            reply_markup=kb,
            parse_mode=ParseMode.HTML,
        )
        return

    if data.startswith("uset:toggle:"):
        col = data.split(":")[2]
        if col in ("notifications", "privacy_public"):
            new_v = 0 if udata[col] else 1
            with db.transaction() as conn:
                conn.execute(f"UPDATE user_settings SET {col} = ? WHERE user_id = ?", (new_v, user.id))
            await query.answer("Setting updated!")
            query.data = "menu:settings"
            await unified_callback_handler(update, context)
        return

    if data.startswith("menu:help:"):
        page = int(data.split(":")[2])
        await send_help_page(update, lang, page=page, edit=True)
        return

    if data == "ai:prompt":
        context.user_data["awaiting_input"] = "ai_chat"
        await query.edit_message_text(
            "💬 <b>AI CHAT MODE ACTIVE</b>\n\nType and send your message now:",
            reply_markup=Keyboards.back_home(lang, "menu:ai"),
            parse_mode=ParseMode.HTML,
        )
        return

    if data.startswith("ai:persona:"):
        persona = data.split(":")[2]
        if persona in ("balanced", "coder", "creative", "teacher"):
            with db.transaction() as conn:
                conn.execute(
                    "UPDATE user_settings SET ai_persona = ? WHERE user_id = ?", (persona, user.id)
                )
            await query.answer(f"AI Persona set to {persona.title()}")
            await query.edit_message_reply_markup(reply_markup=Keyboards.ai_menu(lang, persona))
        return

    if data == "ai:clear":
        with db.transaction() as conn:
            conn.execute("DELETE FROM ai_history WHERE user_id = ?", (user.id,))
        await query.answer("🗑 Conversation history cleared!", show_alert=True)
        return

    if data.startswith("eco:"):
        act = data.split(":")[1]
        if act in ("daily", "weekly", "work"):
            res = await _claim_timed_reward(user.id, act)
            await query.edit_message_text(
                res, reply_markup=Keyboards.economy_menu(lang), parse_mode=ParseMode.HTML
            )
            return
        if act == "achievements":
            await cmd_achievements(update, context)
            return

    if data.startswith("mod:"):
        if not await is_user_admin(chat, user.id):
            await query.answer("Admins only!", show_alert=True)
            return
        parts = data.split(":")
        if parts[1] == "cancel":
            await query.edit_message_text("❌ Moderation action cancelled.")
            return
        if parts[1] == "ban":
            target_id = int(parts[2])
            reason = context.chat_data.pop(f"mod_reason_{target_id}", "")
            await chat.ban_member(target_id)
            _log_mod(chat.id, target_id, user.id, "ban", reason)
            await query.edit_message_text(
                f"🔨 User <code>{target_id}</code> has been permanently banned.",
                parse_mode=ParseMode.HTML,
            )
            return

    if data.startswith("admin:"):
        if not is_owner:
            await query.answer(t(lang, "owner_only"), show_alert=True)
            return
        sub = data.split(":")[1]
        if sub == "home":
            await query.edit_message_text(
                "👑 <b>BMT ULTIMATE AI — OWNER CONTROL PANEL</b>",
                reply_markup=Keyboards.admin_menu(),
                parse_mode=ParseMode.HTML,
            )
        elif sub == "close":
            await query.delete_message()
        elif sub == "stats":
            with db.connect() as conn:
                u_all = conn.execute("SELECT COUNT(*) AS c FROM users").fetchone()["c"]
                u_ban = conn.execute("SELECT COUNT(*) AS c FROM users WHERE is_banned = 1").fetchone()["c"]
                g_all = conn.execute("SELECT COUNT(*) AS c FROM groups WHERE is_active = 1").fetchone()["c"]
                coins_sum = conn.execute("SELECT COALESCE(SUM(balance), 0) AS s FROM economy").fetchone()["s"]
            await query.edit_message_text(
                f"📊 <b>OWNER BOT TELEMETRY</b>\n\n"
                f"◈ Total Users: <b>{u_all:,}</b> (Banned: {u_ban})\n"
                f"◈ Active Groups: <b>{g_all:,}</b>\n"
                f"◈ Circulating Coins: <b>{coins_sum:,}</b>\n"
                f"◈ Maintenance Mode: <b>{db.get_setting('maintenance_mode')}</b>\n"
                f"◈ Text AI: <b>{db.get_setting('ai_enabled')}</b> | Image AI: <b>{db.get_setting('image_enabled')}</b> | Games: <b>{db.get_setting('games_enabled')}</b>",
                reply_markup=Keyboards.back_home(lang, "admin:home"),
                parse_mode=ParseMode.HTML,
            )
        elif sub == "db":
            size_kb = round(os.path.getsize(Config.DATABASE_PATH) / 1024, 2) if os.path.exists(Config.DATABASE_PATH) else 0
            await query.edit_message_text(
                f"🗄 <b>SQLITE DATABASE DIAGNOSTICS</b>\n\n"
                f"◈ Path: <code>{safe_html(Config.DATABASE_PATH)}</code>\n"
                f"◈ File Size: <b>{size_kb} KB</b>\n"
                f"◈ Journal Mode: <b>WAL</b>\n"
                f"◈ Schema Version: <b>v{Config.SCHEMA_VERSION}</b>",
                reply_markup=Keyboards.back_home(lang, "admin:home"),
                parse_mode=ParseMode.HTML,
            )
        elif sub == "groups":
            with db.connect() as conn:
                rows = conn.execute(
                    "SELECT chat_id, title FROM groups WHERE is_active = 1 ORDER BY updated_at DESC LIMIT 15"
                ).fetchall()
            glist = "\n".join(f"• <b>{safe_html(r['title'])}</b> (<code>{r['chat_id']}</code>)" for r in rows) or "No groups yet."
            await query.edit_message_text(
                f"👥 <b>RECENT ACTIVE GROUPS</b>\n\n{glist}",
                reply_markup=Keyboards.back_home(lang, "admin:home"),
                parse_mode=ParseMode.HTML,
            )
        elif sub == "toggle":
            setting_key = data.split(":")[2]
            cur = db.get_setting(setting_key, "0")
            nxt = "0" if cur == "1" else "1"
            db.set_setting(setting_key, nxt)
            await query.answer(f"{setting_key} -> {'ON' if nxt == '1' else 'OFF'}", show_alert=True)
            query.data = "admin:stats"
            await unified_callback_handler(update, context)
        elif sub == "ban_prompt":
            context.user_data["awaiting_input"] = "owner_ban"
            await query.edit_message_text(
                "🚫 Send the numeric <b>User ID</b> to ban from BMT ULTIMATE AI:",
                reply_markup=Keyboards.back_home(lang, "admin:home"),
                parse_mode=ParseMode.HTML,
            )
        elif sub == "unban_prompt":
            context.user_data["awaiting_input"] = "owner_unban"
            await query.edit_message_text(
                "✅ Send the numeric <b>User ID</b> to unban:",
                reply_markup=Keyboards.back_home(lang, "admin:home"),
                parse_mode=ParseMode.HTML,
            )
        elif sub == "broadcast":
            context.user_data["awaiting_input"] = "owner_broadcast"
            await query.edit_message_text(
                "📢 <b>GLOBAL BROADCAST</b>\n\nSend the announcement message you wish to broadcast to all users and groups:",
                reply_markup=Keyboards.back_home(lang, "admin:home"),
                parse_mode=ParseMode.HTML,
            )
        elif sub == "broadcast_exec":
            msg_text = context.user_data.pop("broadcast_draft", None)
            if not msg_text:
                await query.answer("Draft expired.", show_alert=True)
                return
            await query.edit_message_text("📡 <i>Broadcasting in progress...</i>", parse_mode=ParseMode.HTML)
            with db.connect() as conn:
                u_ids = [r["user_id"] for r in conn.execute("SELECT user_id FROM users WHERE is_banned = 0").fetchall()]
                g_ids = [r["chat_id"] for r in conn.execute("SELECT chat_id FROM groups WHERE is_active = 1").fetchall()]
            targets = list(set(u_ids + g_ids))
            sent, failed = 0, 0
            for cid in targets:
                try:
                    await context.bot.send_message(
                        cid,
                        f"📢 <b>ANNOUNCEMENT</b>\n\n{safe_html(msg_text)}",
                        parse_mode=ParseMode.HTML,
                    )
                    sent += 1
                    await asyncio.sleep(0.05)
                except RetryAfter as ra:
                    await asyncio.sleep(ra.retry_after)
                except TelegramError:
                    failed += 1
            await query.edit_message_text(
                f"✅ <b>Broadcast Complete</b>\n\n◈ Delivered: <b>{sent}</b>\n◈ Failed/Blocked: <b>{failed}</b>",
                reply_markup=Keyboards.admin_menu(),
                parse_mode=ParseMode.HTML,
            )
        elif sub == "eco_info":
            await query.edit_message_text(
                f"💰 <b>ECONOMY PARAMETERS</b>\n\n"
                f"◈ Daily Reward: <b>{db.get_setting('daily_reward')} Coins</b>\n"
                f"◈ Weekly Reward: <b>{db.get_setting('weekly_reward')} Coins</b>\n"
                f"◈ Work Range: <b>{db.get_setting('work_min')}–{db.get_setting('work_max')} Coins</b>\n"
                f"◈ Game Win Reward: <b>{db.get_setting('game_win_coins')} Coins + {db.get_setting('game_win_xp')} XP</b>",
                reply_markup=Keyboards.back_home(lang, "admin:home"),
                parse_mode=ParseMode.HTML,
            )
        elif sub == "restart_info":
            await query.edit_message_text(
                "🔄 <b>RENDER WORKER RESTART INSTRUCTIONS</b>\n\n"
                "1. Open your Render Dashboard → Background Worker service.\n"
                "2. Click <b>Manual Deploy → Restart Service</b>.\n"
                "3. Because SQLite is mounted on <code>/var/data</code>, all user data, balances, and group rules persist safely across restarts.",
                reply_markup=Keyboards.back_home(lang, "admin:home"),
                parse_mode=ParseMode.HTML,
            )


async def handle_new_members(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.effective_message
    chat = update.effective_chat
    if not msg or not msg.new_chat_members:
        return
    gdata = db.ensure_group(chat)
    for member in msg.new_chat_members:
        if member.id == context.bot.id:
            await chat.send_message(
                "⚜️ <b>BMT ULTIMATE AI Activated!</b>\n"
                "Promote me to Administrator to enable Anti-Link, Flood Guard, Warnings, and Moderation commands.\n"
                "Type <code>/help</code> to explore all features.",
                parse_mode=ParseMode.HTML,
            )
            continue
        db.ensure_user(member)
        if gdata.get("welcome_enabled"):
            tpl = gdata.get("welcome_text") or "Welcome {mention} to {title}!"
            rendered = (
                tpl.replace("{mention}", f"<a href='tg://user?id={member.id}'>{safe_html(member.first_name)}</a>")
                .replace("{name}", safe_html(member.first_name))
                .replace("{title}", safe_html(chat.title or "this group"))
            )
            await chat.send_message(rendered, parse_mode=ParseMode.HTML)


async def handle_left_member(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.effective_message
    chat = update.effective_chat
    if not msg or not msg.left_chat_member:
        return
    member = msg.left_chat_member
    if member.id == context.bot.id:
        with db.transaction() as conn:
            conn.execute("UPDATE groups SET is_active = 0 WHERE chat_id = ?", (chat.id,))
        return
    gdata = db.ensure_group(chat)
    if gdata.get("goodbye_enabled"):
        tpl = gdata.get("goodbye_text") or "Goodbye {name}!"
        rendered = tpl.replace("{name}", safe_html(member.first_name)).replace(
            "{title}", safe_html(chat.title or "this group")
        )
        await chat.send_message(rendered, parse_mode=ParseMode.HTML)


async def handle_text_messages(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.effective_message
    user = update.effective_user
    chat = update.effective_chat
    if not msg or not user or not msg.text:
        return

    text = msg.text.strip()
    udata = db.ensure_user(user)
    lang = udata.get("language", "en")

    if udata.get("afk_reason"):
        with db.transaction() as conn:
            conn.execute("UPDATE users SET afk_reason = NULL, afk_since = NULL WHERE user_id = ?", (user.id,))
        await msg.reply_text(f"👋 Welcome back, <b>{safe_html(user.first_name)}</b>! AFK removed.", parse_mode=ParseMode.HTML)

    if msg.reply_to_message and msg.reply_to_message.from_user:
        r_uid = msg.reply_to_message.from_user.id
        with db.connect() as conn:
            r_row = conn.execute("SELECT first_name, afk_reason FROM users WHERE user_id = ?", (r_uid,)).fetchone()
        if r_row and r_row["afk_reason"]:
            await msg.reply_text(
                f"💤 <b>{safe_html(r_row['first_name'])}</b> is currently AFK: <i>{safe_html(r_row['afk_reason'])}</i>",
                parse_mode=ParseMode.HTML,
            )

    if chat.type in (ChatType.GROUP, ChatType.SUPERGROUP):
        gdata = db.ensure_group(chat)
        is_admin = await is_user_admin(chat, user.id)

        if not is_admin:
            if gdata.get("antilink") and re.search(r"(https?://|t\.me/|www\.)", text, re.IGNORECASE):
                try:
                    await msg.delete()
                    await chat.send_message(
                        f"🚫 <b>{safe_html(user.first_name)}</b>, external links are prohibited in this group.",
                        parse_mode=ParseMode.HTML,
                    )
                except TelegramError:
                    pass
                return

            flimit = int(gdata.get("flood_limit") or 0)
            if flimit > 0:
                fkey = (chat.id, user.id)
                now_m = time.monotonic()
                history = [ts for ts in _FLOOD_TRACKER.get(fkey, []) if now_m - ts <= 5.0]
                history.append(now_m)
                _FLOOD_TRACKER[fkey] = history
                if len(history) > flimit:
                    try:
                        await msg.delete()
                    except TelegramError:
                        pass
                    return

            if gdata.get("antispam") and (len(text) > 350 and len(set(text)) < 8):
                try:
                    await msg.delete()
                except TelegramError:
                    pass
                return

        with db.connect() as conn:
            f_rows = conn.execute(
                "SELECT keyword, reply_text FROM filters WHERE chat_id = ?", (chat.id,)
            ).fetchall()
        lower_txt = text.lower()
        for fr in f_rows:
            if re.search(rf"\b{re.escape(fr['keyword'])}\b", lower_txt):
                await msg.reply_text(safe_html(fr["reply_text"]), parse_mode=ParseMode.HTML)
                break

    awaiting = context.user_data.get("awaiting_input")
    if awaiting and chat.type == ChatType.PRIVATE:
        context.user_data.pop("awaiting_input", None)
        if awaiting == "ai_chat":
            await chat.send_action(ChatAction.TYPING)
            status = await msg.reply_text("🤖 <i>Thinking...</i>", parse_mode=ParseMode.HTML)
            reply = await AIService.generate_text(user.id, text, udata["ai_persona"], lang)
            await status.edit_text(f"🤖 <b>BMT ULTIMATE AI</b>\n\n{safe_html(reply)}", parse_mode=ParseMode.HTML)
            return

        if awaiting == "image_gen":
            await chat.send_action(ChatAction.UPLOAD_PHOTO)
            status = await msg.reply_text("🎨 <i>Generating HD image...</i>", parse_mode=ParseMode.HTML)
            img_bytes, st = await AIService.generate_image(user.id, text)
            if not img_bytes:
                await status.edit_text(st, parse_mode=ParseMode.HTML)
                return
            await status.delete()
            bio = io.BytesIO(img_bytes)
            bio.name = "bmt_ai.png"
            await msg.reply_photo(
                photo=InputFile(bio),
                caption=f"🎨 <b>Prompt:</b> <i>{safe_html(text[:200])}\n\nCreator: @Unkonwn_BMT</i>",
                parse_mode=ParseMode.HTML,
            )
            return

        if user.id == Config.OWNER_ID:
            if awaiting == "owner_ban" and text.isdigit():
                tid = int(text)
                with db.transaction() as conn:
                    conn.execute("UPDATE users SET is_banned = 1 WHERE user_id = ?", (tid,))
                await msg.reply_text(f"🚫 User <code>{tid}</code> banned.", reply_markup=Keyboards.admin_menu(), parse_mode=ParseMode.HTML)
                return
            if awaiting == "owner_unban" and text.isdigit():
                tid = int(text)
                with db.transaction() as conn:
                    conn.execute("UPDATE users SET is_banned = 0 WHERE user_id = ?", (tid,))
                await msg.reply_text(f"✅ User <code>{tid}</code> unbanned.", reply_markup=Keyboards.admin_menu(), parse_mode=ParseMode.HTML)
                return
            if awaiting == "owner_broadcast":
                context.user_data["broadcast_draft"] = text
                kb = InlineKeyboardMarkup(
                    [
                        [
                            InlineKeyboardButton("✅ Send Broadcast Now", callback_data="admin:broadcast_exec"),
                            InlineKeyboardButton("❌ Cancel", callback_data="admin:home"),
                        ]
                    ]
                )
                await msg.reply_text(
                    f"📢 <b>CONFIRM BROADCAST PREVIEW</b>\n\n{safe_html(text)}",
                    reply_markup=kb,
                    parse_mode=ParseMode.HTML,
                )
                return

    if chat.type == ChatType.PRIVATE and not text.startswith("/"):
        if user.id != Config.OWNER_ID and udata.get("is_banned"):
            return
        await chat.send_action(ChatAction.TYPING)
        reply = await AIService.generate_text(user.id, text, udata["ai_persona"], lang)
        await msg.reply_text(f"🤖 <b>BMT ULTIMATE AI</b>\n\n{safe_html(reply)}", parse_mode=ParseMode.HTML)


# ==============================================================================
# 9. APPLICATION BOOTSTRAP & LIFECYCLE
# ==============================================================================


async def post_init(application: Application) -> None:
    commands = [
        BotCommand("start", "Open BMT ULTIMATE AI Main Menu"),
        BotCommand("help", "View all commands & guides"),
        BotCommand("ai", "Ask the AI Assistant"),
        BotCommand("image", "Generate AI Images"),
        BotCommand("games", "Open 10-Game Arcade Center"),
        BotCommand("balance", "Check wallet & XP level"),
        BotCommand("daily", "Claim daily coin reward"),
        BotCommand("leaderboard", "Global wealth & XP rankings"),
        BotCommand("profile", "View your profile card"),
        BotCommand("groupstats", "View group protection stats"),
    ]
    try:
        await application.bot.set_my_commands(commands)
        logger.info("Bot command menu registered with Telegram.")
    except TelegramError as exc:
        logger.warning("Failed to set bot commands: %s", exc)


async def global_error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.error("Unhandled exception while processing update:", exc_info=context.error)


def build_application() -> Application:
    if not Config.BOT_TOKEN:
        raise RuntimeError(
            "CRITICAL: BOT_TOKEN environment variable is missing. Set BOT_TOKEN before starting."
        )

    app = ApplicationBuilder().token(Config.BOT_TOKEN).post_init(post_init).build()

    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("help", cmd_help))
    app.add_handler(CommandHandler("profile", cmd_profile))
    app.add_handler(CommandHandler("admin", cmd_admin))

    app.add_handler(CommandHandler("ai", cmd_ai))
    app.add_handler(CommandHandler("clearai", cmd_clearai))
    app.add_handler(CommandHandler("image", cmd_image))

    app.add_handler(CommandHandler("games", cmd_games))
    app.add_handler(CommandHandler("numberguess", cmd_numberguess))
    app.add_handler(CommandHandler("rps", cmd_rps))
    app.add_handler(CommandHandler("dice", cmd_dice))
    app.add_handler(CommandHandler("quiz", cmd_quiz))
    app.add_handler(CommandHandler("mathgame", cmd_mathgame))
    app.add_handler(CommandHandler("wordscramble", cmd_wordscramble))
    app.add_handler(CommandHandler("riddle", cmd_riddle))
    app.add_handler(CommandHandler("coinflip", cmd_coinflip))
    app.add_handler(CommandHandler("tictactoe", cmd_tictactoe))
    app.add_handler(CommandHandler("multiplayerquiz", cmd_multiplayerquiz))

    app.add_handler(CommandHandler("balance", cmd_balance))
    app.add_handler(CommandHandler("daily", cmd_daily))
    app.add_handler(CommandHandler("weekly", cmd_weekly))
    app.add_handler(CommandHandler("work", cmd_work))
    app.add_handler(CommandHandler("pay", cmd_pay))
    app.add_handler(CommandHandler("leaderboard", cmd_leaderboard))
    app.add_handler(CommandHandler("level", cmd_profile))
    app.add_handler(CommandHandler("achievements", cmd_achievements))

    app.add_handler(CommandHandler(["welcome", "goodbye", "antilink", "antispam"], cmd_toggle_group_setting))
    app.add_handler(CommandHandler("flood", cmd_flood))
    app.add_handler(CommandHandler("filter", cmd_filter))
    app.add_handler(CommandHandler("unfilter", cmd_unfilter))
    app.add_handler(CommandHandler("rules", cmd_rules))
    app.add_handler(CommandHandler("setrules", cmd_setrules))
    app.add_handler(CommandHandler("note", cmd_note))
    app.add_handler(CommandHandler("get", cmd_get_note))
    app.add_handler(CommandHandler("afk", cmd_afk))
    app.add_handler(CommandHandler("back", cmd_back))
    app.add_handler(CommandHandler("report", cmd_report))
    app.add_handler(CommandHandler("groupstats", cmd_groupstats))

    app.add_handler(CommandHandler("ban", cmd_ban))
    app.add_handler(CommandHandler("unban", cmd_unban))
    app.add_handler(CommandHandler("mute", cmd_mute))
    app.add_handler(CommandHandler("unmute", cmd_unmute))
    app.add_handler(CommandHandler("kick", cmd_kick))
    app.add_handler(CommandHandler("warn", cmd_warn))
    app.add_handler(CommandHandler("warnings", cmd_warnings))
    app.add_handler(CommandHandler("resetwarn", cmd_resetwarn))
    app.add_handler(CommandHandler("purge", cmd_purge))
    app.add_handler(CommandHandler("pin", cmd_pin))
    app.add_handler(CommandHandler("unpin", cmd_unpin))
    app.add_handler(CommandHandler("promote", cmd_promote))
    app.add_handler(CommandHandler("demote", cmd_demote))
    app.add_handler(CommandHandler("restrict", cmd_restrict))
    app.add_handler(CommandHandler("unrestrict", cmd_unrestrict))
    app.add_handler(CommandHandler("userinfo", cmd_userinfo))
    app.add_handler(CommandHandler("id", cmd_id))
    app.add_handler(CommandHandler("adminlist", cmd_adminlist))

    app.add_handler(CallbackQueryHandler(unified_callback_handler))
    app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, handle_new_members))
    app.add_handler(MessageHandler(filters.StatusUpdate.LEFT_CHAT_MEMBER, handle_left_member))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_messages))

    app.add_error_handler(global_error_handler)
    return app


def main() -> None:
    logger.info("Starting BMT ULTIMATE AI...")

    # Start Flask Web Server
    start_flask()

    # Start Telegram Bot
    application = build_application()
    application.run_polling(
        drop_pending_updates=True,
        allowed_updates=Update.ALL_TYPES
    )


if __name__ == "__main__":
    main()
