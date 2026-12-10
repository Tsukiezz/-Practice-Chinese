"""SQLite storage shared by Admin and learner integrations."""
import json
import os
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path

from config import load_environment


load_environment()
DB_PATH = Path(os.environ.get("DATABASE_PATH", Path(__file__).with_name("hanzi_go.db")))


@contextmanager
def database():
    url = os.environ.get("TURSO_DATABASE_URL", "").strip()
    if url or os.environ.get("HANZIGO_DB_DRIVER") == "libsql":
        from cloud_database import connect
        conn = connect(url or DB_PATH, auth_token=os.environ.get("TURSO_AUTH_TOKEN", ""))
    else:
        conn = sqlite3.connect(DB_PATH, timeout=15)
        conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def row_to_dict(row):
    if row is None:
        return {}
    if hasattr(row, "keys"):
        return {str(k): row[k] for k in row.keys()}
    return dict(row)




def audit(conn, actor, action, entity, entity_id, before=None, after=None):
    conn.execute(
        "INSERT INTO audit_logs(actor_id,action,entity,entity_id,before_json,after_json,created_at) VALUES(?,?,?,?,?,?,?)",
        (actor, action, entity, str(entity_id), json.dumps(before, ensure_ascii=False),
         json.dumps(after, ensure_ascii=False), int(time.time())),
    )


def init_auth_tables(conn):
    """Ensure verification_codes table and index exist for OTP flows."""
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS verification_codes (
        id INTEGER PRIMARY KEY, email TEXT NOT NULL, code TEXT NOT NULL,
        purpose TEXT NOT NULL CHECK(purpose IN ('register','forgot_password')),
        temp_data_json TEXT NOT NULL DEFAULT '{}',
        expires_at INTEGER NOT NULL, created_at INTEGER NOT NULL,
        used INTEGER NOT NULL DEFAULT 0
    );
    CREATE INDEX IF NOT EXISTS verification_codes_lookup ON verification_codes(email, purpose, used);
    CREATE TABLE IF NOT EXISTS request_limits (
        key TEXT PRIMARY KEY, window INTEGER NOT NULL, count INTEGER NOT NULL
    );
    """)
    columns = {row['name'] for row in conn.execute('PRAGMA table_info(verification_codes)')}
    if 'attempts' not in columns:
        try:
            conn.execute('ALTER TABLE verification_codes ADD COLUMN attempts INTEGER NOT NULL DEFAULT 0')
        except sqlite3.OperationalError:
            # Another cold-start instance may have completed the same migration.
            if 'attempts' not in {row['name'] for row in conn.execute('PRAGMA table_info(verification_codes)')}:
                raise
    from otp_security import migrate_legacy_codes
    migrate_legacy_codes(conn)


def init_voucher_history(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS voucher_direct_uses (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            code TEXT NOT NULL,
            used_at INTEGER NOT NULL
        )
    """)
    conn.execute("CREATE INDEX IF NOT EXISTS idx_voucher_direct_uses_user ON voucher_direct_uses(user_id, used_at)")


def init_ai_config_columns(conn):
    """Upgrade existing cloud and local AI settings without replacing values."""
    columns = {row['name'] for row in conn.execute('PRAGMA table_info(ai_config)')}
    for name, definition in (
        ('chat_prompt', 'TEXT'),
        ('chat_decline_message', 'TEXT'),
        ('chat_strict_mode', 'INTEGER NOT NULL DEFAULT 1'),
    ):
        if name not in columns:
            conn.execute(f'ALTER TABLE ai_config ADD COLUMN {name} {definition}')


def init_db():
    with database() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL, salt TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'student' CHECK(role IN ('student','admin')),
            is_active INTEGER NOT NULL DEFAULT 1, created_at INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS sessions (
            token_hash TEXT PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
            expires_at INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS vocabulary (
            id INTEGER PRIMARY KEY, hanzi TEXT NOT NULL UNIQUE, pinyin TEXT NOT NULL,
            meaning TEXT NOT NULL, hsk INTEGER NOT NULL CHECK(hsk BETWEEN 1 AND 6),
            example TEXT NOT NULL DEFAULT '', audio_url TEXT NOT NULL DEFAULT '',
            strokes_json TEXT NOT NULL DEFAULT '[]', version INTEGER NOT NULL DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS exams (
            id INTEGER PRIMARY KEY, title TEXT NOT NULL, hsk INTEGER NOT NULL CHECK(hsk BETWEEN 1 AND 6),
            status TEXT NOT NULL DEFAULT 'draft' CHECK(status IN ('draft','published','hidden')),
            duration_minutes INTEGER NOT NULL, questions_json TEXT NOT NULL,
            version INTEGER NOT NULL DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS exam_words (
            exam_id INTEGER NOT NULL REFERENCES exams(id) ON DELETE CASCADE,
            word_id INTEGER NOT NULL REFERENCES vocabulary(id) ON DELETE RESTRICT,
            PRIMARY KEY(exam_id,word_id)
        );
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
            exam_id INTEGER REFERENCES exams(id) ON DELETE RESTRICT,
            kind TEXT NOT NULL CHECK(kind IN ('exam','handwriting','writing')),
            content TEXT NOT NULL, score REAL NOT NULL CHECK(score BETWEEN 0 AND 100),
            original_score REAL NOT NULL, feedback TEXT NOT NULL DEFAULT '',
            graded_by TEXT NOT NULL CHECK(graded_by IN ('automatic','ai','admin')),
            version INTEGER NOT NULL DEFAULT 1, created_at INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS score_overrides (
            id INTEGER PRIMARY KEY, result_id INTEGER NOT NULL REFERENCES results(id),
            admin_id INTEGER NOT NULL REFERENCES users(id), old_score REAL NOT NULL,
            new_score REAL NOT NULL, reason TEXT NOT NULL, created_at INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS ai_config (
            id INTEGER PRIMARY KEY CHECK(id=1), model TEXT NOT NULL,
            system_prompt TEXT NOT NULL, temperature REAL NOT NULL, max_tokens INTEGER NOT NULL,
            enabled INTEGER NOT NULL DEFAULT 0, version INTEGER NOT NULL DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS ai_usage (
            id INTEGER PRIMARY KEY, user_id INTEGER REFERENCES users(id), module TEXT NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('success','error')), created_at INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS dictionary_history (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            word_id INTEGER NOT NULL REFERENCES vocabulary(id) ON DELETE CASCADE,
            query TEXT NOT NULL DEFAULT '', lookup_count INTEGER NOT NULL DEFAULT 1,
            last_looked_at INTEGER NOT NULL,
            UNIQUE(user_id,word_id)
        );
        CREATE TABLE IF NOT EXISTS review_progress (
            source_result_id INTEGER PRIMARY KEY REFERENCES results(id) ON DELETE CASCADE,
            user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            latest_result_id INTEGER REFERENCES results(id) ON DELETE SET NULL,
            completed_at INTEGER, updated_at INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS review_attempts (
            result_id INTEGER PRIMARY KEY REFERENCES results(id) ON DELETE CASCADE,
            source_result_id INTEGER NOT NULL REFERENCES results(id) ON DELETE CASCADE,
            user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            created_at INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS capability_reports (
            user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
            fingerprint TEXT NOT NULL, feedback TEXT NOT NULL,
            strengths_json TEXT NOT NULL, improvements_json TEXT NOT NULL,
            updated_at INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS grammar_cache (
            input_hash TEXT PRIMARY KEY,
            response_json TEXT NOT NULL,
            created_at INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS saved_words (
            user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            word_id INTEGER NOT NULL REFERENCES vocabulary(id) ON DELETE RESTRICT,
            created_at INTEGER NOT NULL,
            PRIMARY KEY(user_id,word_id)
        );
        CREATE TABLE IF NOT EXISTS essay_cache (
            input_hash TEXT PRIMARY KEY,
            response_json TEXT NOT NULL,
            created_at INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS audit_logs (
            id INTEGER PRIMARY KEY, actor_id INTEGER NOT NULL REFERENCES users(id),
            action TEXT NOT NULL, entity TEXT NOT NULL, entity_id TEXT NOT NULL,
            before_json TEXT NOT NULL, after_json TEXT NOT NULL, created_at INTEGER NOT NULL
        );
        CREATE INDEX IF NOT EXISTS results_user ON results(user_id,created_at);
        CREATE INDEX IF NOT EXISTS sessions_user ON sessions(user_id);
        CREATE TABLE IF NOT EXISTS appeals (
            id INTEGER PRIMARY KEY, result_id INTEGER NOT NULL REFERENCES results(id),
            user_id INTEGER NOT NULL REFERENCES users(id), reason TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending','resolved')),
            response TEXT NOT NULL DEFAULT '', reviewer_id INTEGER REFERENCES users(id),
            created_at INTEGER NOT NULL, resolved_at INTEGER,
            version INTEGER NOT NULL DEFAULT 1
        );
        CREATE UNIQUE INDEX IF NOT EXISTS appeals_pending ON appeals(result_id) WHERE status='pending';

        CREATE INDEX IF NOT EXISTS dictionary_history_user ON dictionary_history(user_id,last_looked_at);
        CREATE INDEX IF NOT EXISTS review_progress_user ON review_progress(user_id,completed_at);
        CREATE INDEX IF NOT EXISTS review_attempts_source ON review_attempts(source_result_id,created_at);

        CREATE TABLE IF NOT EXISTS verification_codes (
            id INTEGER PRIMARY KEY, email TEXT NOT NULL, code TEXT NOT NULL,
            purpose TEXT NOT NULL CHECK(purpose IN ('register','forgot_password')),
            temp_data_json TEXT NOT NULL DEFAULT '{}',
            expires_at INTEGER NOT NULL, created_at INTEGER NOT NULL,
            used INTEGER NOT NULL DEFAULT 0
        );
        CREATE INDEX IF NOT EXISTS verification_codes_lookup ON verification_codes(email, purpose, used);
        """)
        # Additive, idempotent migration: preserve existing accounts and sessions.
        init_auth_tables(conn)
        user_cols = {row['name'] for row in conn.execute('PRAGMA table_info(users)')}
        if 'version' not in user_cols:
            conn.execute('ALTER TABLE users ADD COLUMN version INTEGER NOT NULL DEFAULT 1')
        if 'premium_until' not in user_cols:
            conn.execute('ALTER TABLE users ADD COLUMN premium_until INTEGER NOT NULL DEFAULT 0')
        if 'streak_freezes' not in user_cols:
            conn.execute('ALTER TABLE users ADD COLUMN streak_freezes INTEGER NOT NULL DEFAULT 0')

        conn.executescript("""
        CREATE TABLE IF NOT EXISTS sepay_config (
            id INTEGER PRIMARY KEY CHECK(id=1),
            bank_name TEXT NOT NULL DEFAULT 'MSB',
            bank_account TEXT NOT NULL DEFAULT '80001795444',
            account_holder TEXT NOT NULL DEFAULT 'NGUYEN VO VINH NGUYEN',
            merchant_id TEXT NOT NULL DEFAULT 'SP-LIVE-O573535',
            api_key TEXT NOT NULL DEFAULT '',
            is_active INTEGER NOT NULL DEFAULT 1,
            version INTEGER NOT NULL DEFAULT 1
        );
        """)

        sepay_cols = {row['name'] for row in conn.execute('PRAGMA table_info(sepay_config)')}
        if 'merchant_id' not in sepay_cols:
            conn.execute("ALTER TABLE sepay_config ADD COLUMN merchant_id TEXT NOT NULL DEFAULT 'SP-LIVE-O573535'")

        conn.execute("""
            INSERT OR IGNORE INTO sepay_config(id, bank_name, bank_account, account_holder, merchant_id, api_key)
            VALUES(1, 'MSB', '80001795444', 'NGUYEN VO VINH NGUYEN', 'SP-LIVE-O573535', '')
        """)

        conn.execute("""
            UPDATE sepay_config
            SET merchant_id = CASE WHEN merchant_id = '' THEN 'SP-LIVE-O573535' ELSE merchant_id END,
                api_key = CASE WHEN api_key = '' THEN '' ELSE api_key END,
                account_holder = CASE WHEN account_holder = 'NGUYEN VO VINH NIEN' THEN 'NGUYEN VO VINH NGUYEN' ELSE account_holder END,
                bank_name = CASE WHEN bank_account IN ('', '0399888999') THEN 'MSB' ELSE bank_name END,
                bank_account = CASE WHEN bank_account IN ('', '0399888999') THEN '80001795444' ELSE bank_account END
            WHERE id = 1
        """)

        conn.executescript("""

        CREATE TABLE IF NOT EXISTS premium_orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_code TEXT NOT NULL UNIQUE,
            user_id INTEGER NOT NULL REFERENCES users(id),
            plan_type TEXT NOT NULL,
            amount INTEGER NOT NULL,
            original_amount INTEGER NOT NULL,
            voucher_code TEXT,
            discount_percent INTEGER NOT NULL DEFAULT 0,
            status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending','completed','cancelled')),
            payment_gateway TEXT NOT NULL DEFAULT 'sepay',
            sepay_transaction_id TEXT,
            sepay_reference_code TEXT,
            created_at INTEGER NOT NULL,
            completed_at INTEGER
        );
        CREATE INDEX IF NOT EXISTS idx_premium_orders_code ON premium_orders(order_code);
        CREATE INDEX IF NOT EXISTS idx_premium_orders_user ON premium_orders(user_id);

        CREATE TABLE IF NOT EXISTS vouchers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT NOT NULL UNIQUE,
            discount_percent INTEGER NOT NULL DEFAULT 0,
            is_free_month INTEGER NOT NULL DEFAULT 0,
            max_uses INTEGER NOT NULL DEFAULT 1,
            used_count INTEGER NOT NULL DEFAULT 0,
            created_by TEXT NOT NULL DEFAULT 'admin',
            user_id INTEGER,
            description TEXT NOT NULL DEFAULT '',
            is_active INTEGER NOT NULL DEFAULT 1,
            expires_at INTEGER NOT NULL DEFAULT 0,
            created_at INTEGER NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_vouchers_code ON vouchers(code);
        """)
        init_voucher_history(conn)

        ai_cols = {row['name'] for row in conn.execute('PRAGMA table_info(ai_config)')}
        if 'chat_prompt' not in ai_cols:
            conn.execute('ALTER TABLE ai_config ADD COLUMN chat_prompt TEXT')
        if 'chat_decline_message' not in ai_cols:
            conn.execute('ALTER TABLE ai_config ADD COLUMN chat_decline_message TEXT')
        if 'chat_strict_mode' not in ai_cols:
            conn.execute('ALTER TABLE ai_config ADD COLUMN chat_strict_mode INTEGER NOT NULL DEFAULT 1')
        conn.execute("INSERT OR IGNORE INTO ai_config(id,model,system_prompt,temperature,max_tokens) VALUES(1,?,?,0.2,1000)",
                     ("gemini-3.5-flash", "Bạn là giáo viên tiếng Trung. Trả điểm 0–100 và nhận xét bằng tiếng Việt."))
        from premium_benefits import init_benefits
        init_benefits(conn)


def init_listening_exams(conn):
    try:
        try:
            from listening_hsk_data import LISTENING_EXAMS_HSK1_6
        except ImportError:
            import importlib
            mod = importlib.import_module("backend.listening_hsk_data")
            LISTENING_EXAMS_HSK1_6 = getattr(mod, "LISTENING_EXAMS_HSK1_6", [])
        for exam in LISTENING_EXAMS_HSK1_6:
            row = conn.execute("SELECT id FROM exams WHERE title=?", (exam["title"],)).fetchone()
            q_json = json.dumps(exam["questions"], ensure_ascii=False)
            if not row:
                conn.execute(
                    "INSERT INTO exams(title, hsk, status, duration_minutes, questions_json) VALUES(?,?,'published',?,?)",
                    (exam["title"], exam["hsk"], exam["duration_minutes"], q_json)
                )
            else:
                conn.execute(
                    "UPDATE exams SET questions_json=?, duration_minutes=?, hsk=?, status='published' WHERE id=?",
                    (q_json, exam["duration_minutes"], exam["hsk"], row["id"])
                )
    except Exception as e:
        import logging
        logging.getLogger(__name__).warning("init_listening_exams: %s", e)


def init_comprehensive_exams(conn):
    try:
        try:
            from comprehensive_hsk_data import init_comprehensive_exams as _init
            _init(conn)
        except ImportError:
            import importlib
            mod = importlib.import_module("backend.comprehensive_hsk_data")
            mod.init_comprehensive_exams(conn)
    except Exception as e:
        import logging
        logging.getLogger(__name__).warning("init_comprehensive_exams: %s", e)


