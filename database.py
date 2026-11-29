import hashlib
import math
import os
import secrets
import sqlite3
import time
from datetime import datetime, timedelta, timezone

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "iq_platform.db")
DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()

PBKDF2_ITERATIONS = 120000
SESSION_TTL_DAYS = 30

AGE_GROUPS = [
    ("14-17", 14, 17),
    ("18-24", 18, 24),
    ("25-34", 25, 34),
    ("35-44", 35, 44),
    ("45-54", 45, 54),
    ("55-64", 55, 64),
    ("65+",   65, 120),
]

INITIAL_AGE_NORMS = [
    ("psi", "14-17", 49.0, 10.5, 25),
    ("psi", "18-24", 54.0, 10.5, 25),
    ("psi", "25-34", 52.0, 10.5, 25),
    ("psi", "35-44", 48.0, 10.0, 25),
    ("psi", "45-54", 43.0, 9.5,  25),
    ("psi", "55-64", 38.0, 9.0,  25),
    ("psi", "65+",   32.0, 8.5,  25),
    ("wmi", "14-17", 4.7, 1.4, 25),
    ("wmi", "18-24", 5.1, 1.4, 25),
    ("wmi", "25-34", 5.0, 1.4, 25),
    ("wmi", "35-44", 4.7, 1.4, 25),
    ("wmi", "45-54", 4.4, 1.4, 25),
    ("wmi", "55-64", 4.1, 1.4, 25),
    ("wmi", "65+",   3.7, 1.4, 25),
]


def get_age_group(age: int) -> str:
    for label, lo, hi in AGE_GROUPS:
        if lo <= age <= hi:
            return label
    return "14-17" if age < 14 else "65+"


def _tr_fold(s: str) -> str:
    return (s or "").replace("İ", "i").replace("I", "ı").lower()


class _PgCursorWrap:
    def __init__(self, cur):
        self._cur = cur
        self.lastrowid = None

    def execute(self, sql: str, params=()):
        q = sql.replace("?", "%s").replace("COLLATE TR_NOCASE", "").replace("COLLATE NOCASE", "")
        is_insert = q.lstrip().upper().startswith("INSERT") and "RETURNING" not in q.upper() and "ON CONFLICT" not in q.upper()
        if is_insert and ("INTO users" in q or "INTO attempts" in q):
            q = q.rstrip().rstrip(";") + " RETURNING id"
        self._cur.execute(q, params)
        if is_insert and self._cur.description:
            row = self._cur.fetchone()
            self.lastrowid = row["id"] if row else None
        return self

    def fetchone(self):
        return self._cur.fetchone()

    def fetchall(self):
        return self._cur.fetchall()


class _PgConnWrap:
    def __init__(self, conn):
        self._conn = conn

    def cursor(self):
        import psycopg2.extras
        return _PgCursorWrap(self._conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor))

    def commit(self):
        self._conn.commit()

    def rollback(self):
        self._conn.rollback()

    def close(self):
        self._conn.close()


def _is_transient_db_error(exc: Exception) -> bool:
    name = type(exc).__name__.lower()
    msg = str(exc).lower()
    return (
        "operationalerror" in name
        or "interfaceerror" in name
        or "ssl" in msg
        or "timeout" in msg
        or "closed" in msg
        or "eof" in msg
        or "deadlock" in msg
        or "locked" in msg
    )


def get_connection():
    if DATABASE_URL:
        import psycopg2
        url = DATABASE_URL.replace("postgres://", "postgresql://", 1)
        last_err = None
        for attempt in range(3):
            try:
                return _PgConnWrap(psycopg2.connect(url, connect_timeout=15))
            except Exception as exc:
                last_err = exc
                if attempt < 2 and _is_transient_db_error(exc):
                    time.sleep(0.6 * (attempt + 1))
                    continue
                raise
        raise last_err
    conn = sqlite3.connect(DB_PATH, timeout=15.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.create_collation(
        "TR_NOCASE",
        lambda a, b: 0 if _tr_fold(a) == _tr_fold(b) else (-1 if _tr_fold(a) < _tr_fold(b) else 1),
    )
    return conn


def _run_with_retry(fn, retries: int = 2):
    """Execute a DB operation with clean connection lifecycle and retry on Neon wake-up hiccups."""
    last_err = None
    for attempt in range(retries + 1):
        conn = None
        try:
            conn = get_connection()
            result = fn(conn)
            return result
        except Exception as exc:
            if conn is not None:
                try:
                    conn.rollback()
                except Exception:
                    pass
            last_err = exc
            if attempt < retries and _is_transient_db_error(exc):
                time.sleep(0.5 * (attempt + 1))
                continue
            raise
        finally:
            if conn is not None:
                try:
                    conn.close()
                except Exception:
                    pass
    raise last_err


def ping() -> bool:
    def _op(conn):
        cur = conn.cursor()
        cur.execute("SELECT 1 AS ok")
        row = cur.fetchone()
        return bool(row)
    try:
        return _run_with_retry(_op, retries=2)
    except Exception:
        return False


def init_db():
    mode = "PostgreSQL (Neon/DATABASE_URL)" if DATABASE_URL else f"SQLite ({DB_PATH})"
    print(f"[IQ-DB] Veritabanı başlatılıyor: {mode}")

    def _op(conn):
        cur = conn.cursor()
        if DATABASE_URL:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    username TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL DEFAULT '',
                    city TEXT NOT NULL,
                    country TEXT NOT NULL DEFAULT 'Türkiye',
                    age INTEGER NOT NULL DEFAULT 22,
                    age_group TEXT NOT NULL DEFAULT '18-24',
                    leaderboard_mode TEXT NOT NULL DEFAULT 'public',
                    created_at TEXT NOT NULL
                );
            """)
            cur.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS leaderboard_mode TEXT NOT NULL DEFAULT 'public';")
            cur.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    token_hash TEXT PRIMARY KEY,
                    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    created_at TEXT NOT NULL,
                    expires_at TEXT NOT NULL
                );
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS attempts (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    test_id TEXT NOT NULL,
                    test_name TEXT NOT NULL,
                    raw_score INTEGER NOT NULL,
                    total_questions INTEGER NOT NULL,
                    weighted_score DOUBLE PRECISION NOT NULL,
                    max_weighted_score DOUBLE PRECISION NOT NULL,
                    iq_score INTEGER NOT NULL,
                    percentile DOUBLE PRECISION NOT NULL,
                    classification TEXT NOT NULL,
                    duration_seconds INTEGER NOT NULL,
                    domain_breakdown TEXT NOT NULL,
                    completed_at TEXT NOT NULL
                );
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS age_norms (
                    metric TEXT NOT NULL,
                    age_group TEXT NOT NULL,
                    prior_mean DOUBLE PRECISION NOT NULL,
                    prior_sd DOUBLE PRECISION NOT NULL,
                    prior_n INTEGER NOT NULL,
                    live_n INTEGER NOT NULL DEFAULT 0,
                    live_sum DOUBLE PRECISION NOT NULL DEFAULT 0.0,
                    live_sum_sq DOUBLE PRECISION NOT NULL DEFAULT 0.0,
                    PRIMARY KEY (metric, age_group)
                );
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS item_stats (
                    question_id TEXT PRIMARY KEY,
                    attempts_count INTEGER NOT NULL DEFAULT 0,
                    correct_count INTEGER NOT NULL DEFAULT 0
                );
            """)
        else:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL UNIQUE COLLATE NOCASE,
                    password_hash TEXT NOT NULL DEFAULT '',
                    city TEXT NOT NULL,
                    country TEXT NOT NULL DEFAULT 'Türkiye',
                    age INTEGER NOT NULL DEFAULT 22,
                    age_group TEXT NOT NULL DEFAULT '18-24',
                    leaderboard_mode TEXT NOT NULL DEFAULT 'public',
                    created_at TEXT NOT NULL
                );
            """)
            cur.execute("PRAGMA table_info(users)")
            cols = {r["name"] for r in cur.fetchall()}
            if "age" not in cols:
                cur.execute("ALTER TABLE users ADD COLUMN age INTEGER NOT NULL DEFAULT 22")
            if "age_group" not in cols:
                cur.execute("ALTER TABLE users ADD COLUMN age_group TEXT NOT NULL DEFAULT '18-24'")
            if "password_hash" not in cols:
                cur.execute("ALTER TABLE users ADD COLUMN password_hash TEXT NOT NULL DEFAULT ''")
            if "leaderboard_mode" not in cols:
                cur.execute("ALTER TABLE users ADD COLUMN leaderboard_mode TEXT NOT NULL DEFAULT 'public'")

            cur.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    token_hash TEXT PRIMARY KEY,
                    user_id INTEGER NOT NULL,
                    created_at TEXT NOT NULL,
                    expires_at TEXT NOT NULL,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                );
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS attempts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    test_id TEXT NOT NULL,
                    test_name TEXT NOT NULL,
                    raw_score INTEGER NOT NULL,
                    total_questions INTEGER NOT NULL,
                    weighted_score REAL NOT NULL,
                    max_weighted_score REAL NOT NULL,
                    iq_score INTEGER NOT NULL,
                    percentile REAL NOT NULL,
                    classification TEXT NOT NULL,
                    duration_seconds INTEGER NOT NULL,
                    domain_breakdown TEXT NOT NULL,
                    completed_at TEXT NOT NULL,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                );
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS age_norms (
                    metric TEXT NOT NULL,
                    age_group TEXT NOT NULL,
                    prior_mean REAL NOT NULL,
                    prior_sd REAL NOT NULL,
                    prior_n INTEGER NOT NULL,
                    live_n INTEGER NOT NULL DEFAULT 0,
                    live_sum REAL NOT NULL DEFAULT 0.0,
                    live_sum_sq REAL NOT NULL DEFAULT 0.0,
                    PRIMARY KEY (metric, age_group)
                );
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS item_stats (
                    question_id TEXT PRIMARY KEY,
                    attempts_count INTEGER NOT NULL DEFAULT 0,
                    correct_count INTEGER NOT NULL DEFAULT 0
                );
            """)

        for metric, ag, pm, psd, pn in INITIAL_AGE_NORMS:
            cur.execute(
                """
                INSERT INTO age_norms (metric, age_group, prior_mean, prior_sd, prior_n)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(metric, age_group) DO UPDATE SET
                    prior_mean = excluded.prior_mean,
                    prior_sd   = excluded.prior_sd,
                    prior_n    = excluded.prior_n
                """,
                (metric, ag, pm, psd, pn),
            )

        cur.execute("CREATE INDEX IF NOT EXISTS idx_attempts_test_iq ON attempts(test_id, iq_score DESC, duration_seconds ASC);")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_attempts_pct ON attempts(percentile DESC, iq_score DESC, duration_seconds ASC);")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_attempts_user_test ON attempts(user_id, test_id);")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_users_city ON users(city COLLATE NOCASE);")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_users_city_lower ON users(LOWER(city));")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_users_username_lower ON users(LOWER(username));")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_sessions_user ON sessions(user_id);")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_sessions_expires ON sessions(expires_at);")
        conn.commit()

    _run_with_retry(_op, retries=2)
    print(f"[IQ-DB] Veritabanı hazır ({mode})")


# ---------------- PASSWORD HASHING (PBKDF2-SHA256 120k — fast & strong for Render 0.1 CPU) ----------------
def _hash_password(password: str, salt: str | None = None, iterations: int = PBKDF2_ITERATIONS) -> str:
    salt = salt or secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), iterations)
    return f"v2${iterations}${salt}${dk.hex()}"


def _verify_password(password: str, stored_hash: str) -> tuple[bool, bool]:
    if not stored_hash or "$" not in stored_hash:
        return False, False
    parts = stored_hash.split("$")
    if len(parts) == 4 and parts[0] == "v2":
        try:
            iters = int(parts[1])
        except ValueError:
            return False, False
        salt, expected = parts[2], parts[3]
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), iters).hex()
        ok = secrets.compare_digest(dk, expected)
        return ok, (ok and iters < PBKDF2_ITERATIONS)
    if len(parts) == 2:
        salt, expected = parts[0], parts[1]
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 60000).hex()
        ok = secrets.compare_digest(dk, expected)
        return ok, ok
    return False, False


def _hash_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


# ---------------- SESSIONS ----------------
def create_session(user_id: int) -> str:
    raw_token = secrets.token_urlsafe(32)
    token_hash = _hash_token(raw_token)
    now = datetime.now(timezone.utc)
    expires = now + timedelta(days=SESSION_TTL_DAYS)

    def _op(conn):
        cur = conn.cursor()
        cur.execute("DELETE FROM sessions WHERE expires_at < ?", (now.isoformat(),))
        cur.execute(
            "INSERT INTO sessions (token_hash, user_id, created_at, expires_at) VALUES (?, ?, ?, ?)",
            (token_hash, user_id, now.isoformat(), expires.isoformat()),
        )
        conn.commit()
        return raw_token

    return _run_with_retry(_op, retries=2)


def get_user_by_token(raw_token: str):
    if not raw_token or len(raw_token) < 20:
        return None
    token_hash = _hash_token(raw_token.strip())
    now_iso = datetime.now(timezone.utc).isoformat()

    def _op(conn):
        cur = conn.cursor()
        cur.execute(
            """
            SELECT u.id, u.username, u.city, u.country, u.age, u.age_group, COALESCE(u.leaderboard_mode, 'public') AS leaderboard_mode, u.created_at
            FROM sessions s
            JOIN users u ON u.id = s.user_id
            WHERE s.token_hash = ? AND s.expires_at > ?
            """,
            (token_hash, now_iso),
        )
        row = cur.fetchone()
        return dict(row) if row else None

    return _run_with_retry(_op, retries=2)


def revoke_session(raw_token: str):
    if not raw_token:
        return
    token_hash = _hash_token(raw_token.strip())

    def _op(conn):
        cur = conn.cursor()
        cur.execute("DELETE FROM sessions WHERE token_hash = ?", (token_hash,))
        conn.commit()

    _run_with_retry(_op, retries=1)


# ---------------- NORMS & ITEM STATS ----------------
def _compute_norm_from_row(metric: str, row) -> dict:
    if not row:
        return {"mean": 50.0, "sd": 10.0, "live_n": 0, "prior_n": 25}
    pn = row["prior_n"]
    pm = row["prior_mean"]
    psd = row["prior_sd"]
    ln = row["live_n"]
    lsum = row["live_sum"]
    lsum_sq = row["live_sum_sq"]
    if ln <= 0:
        return {"mean": round(pm, 3), "sd": round(psd, 3), "live_n": 0, "prior_n": pn, "live_weight": 0.0}
    live_mean = lsum / ln
    live_var = max(0.0, (lsum_sq / ln) - (live_mean ** 2))
    live_sd = math.sqrt(live_var)
    w_live = min(0.50, ln / (ln + float(pn)))
    w_prior = 1.0 - w_live
    eff_mean = w_prior * pm + w_live * live_mean
    min_sd = 0.6 if metric == "wmi" else 3.5
    eff_sd = max(min_sd, math.sqrt(w_prior * (psd ** 2) + w_live * (live_sd ** 2)))
    return {
        "mean": round(eff_mean, 3),
        "sd": round(eff_sd, 3),
        "live_n": ln,
        "prior_n": pn,
        "live_weight": round(w_live * 100, 1),
    }


def get_scoring_context(age_group: str) -> tuple[dict, dict, dict]:
    """Fetch WMI norm, PSI norm, and all item stats in a SINGLE database connection."""
    def _op(conn):
        cur = conn.cursor()
        cur.execute("SELECT * FROM age_norms WHERE age_group = ?", (age_group,))
        norm_rows = {r["metric"]: r for r in cur.fetchall()}
        wmi_norm = _compute_norm_from_row("wmi", norm_rows.get("wmi"))
        psi_norm = _compute_norm_from_row("psi", norm_rows.get("psi"))
        cur.execute("SELECT question_id, attempts_count, correct_count FROM item_stats")
        item_stats = {
            r["question_id"]: {"attempts": r["attempts_count"], "correct": r["correct_count"]}
            for r in cur.fetchall()
        }
        return wmi_norm, psi_norm, item_stats

    return _run_with_retry(_op, retries=2)


def get_effective_age_norm(metric: str, age_group: str) -> dict:
    def _op(conn):
        cur = conn.cursor()
        cur.execute("SELECT * FROM age_norms WHERE metric = ? AND age_group = ?", (metric, age_group))
        return _compute_norm_from_row(metric, cur.fetchone())

    return _run_with_retry(_op, retries=2)


def update_age_norm(metric: str, age_group: str, value: float):
    def _op(conn):
        cur = conn.cursor()
        cur.execute(
            """
            UPDATE age_norms
            SET live_n = live_n + 1,
                live_sum = live_sum + ?,
                live_sum_sq = live_sum_sq + ?
            WHERE metric = ? AND age_group = ?
            """,
            (value, value * value, metric, age_group),
        )
        conn.commit()

    _run_with_retry(_op, retries=2)


def get_all_item_stats() -> dict:
    def _op(conn):
        cur = conn.cursor()
        cur.execute("SELECT question_id, attempts_count, correct_count FROM item_stats")
        return {
            r["question_id"]: {"attempts": r["attempts_count"], "correct": r["correct_count"]}
            for r in cur.fetchall()
        }

    return _run_with_retry(_op, retries=2)


def update_item_stats(outcomes: list[tuple[str, bool]]):
    if not outcomes:
        return

    def _op(conn):
        cur = conn.cursor()
        # Sort by question_id so concurrent transactions acquire row locks in identical order (deadlock-free)
        for qid, is_correct in sorted(outcomes, key=lambda x: x[0]):
            cur.execute(
                """
                INSERT INTO item_stats (question_id, attempts_count, correct_count)
                VALUES (?, 1, ?)
                ON CONFLICT(question_id) DO UPDATE SET
                    attempts_count = item_stats.attempts_count + 1,
                    correct_count = item_stats.correct_count + excluded.correct_count
                """,
                (qid, 1 if is_correct else 0),
            )
        conn.commit()

    _run_with_retry(_op, retries=2)


def update_live_stats_batch(mcq_outcomes: list[tuple[str, bool]], age_group: str, wmi_raw=None, psi_raw=None):
    """Update item_stats and age_norms in a SINGLE connection; deterministic sort avoids deadlocks."""
    def _op(conn):
        cur = conn.cursor()
        for qid, is_correct in sorted(mcq_outcomes or [], key=lambda x: x[0]):
            cur.execute(
                """
                INSERT INTO item_stats (question_id, attempts_count, correct_count)
                VALUES (?, 1, ?)
                ON CONFLICT(question_id) DO UPDATE SET
                    attempts_count = item_stats.attempts_count + 1,
                    correct_count = item_stats.correct_count + excluded.correct_count
                """,
                (qid, 1 if is_correct else 0),
            )
        if wmi_raw is not None:
            v = float(wmi_raw)
            cur.execute(
                """
                UPDATE age_norms
                SET live_n = live_n + 1, live_sum = live_sum + ?, live_sum_sq = live_sum_sq + ?
                WHERE metric = 'wmi' AND age_group = ?
                """,
                (v, v * v, age_group),
            )
        if psi_raw is not None:
            v = float(psi_raw)
            cur.execute(
                """
                UPDATE age_norms
                SET live_n = live_n + 1, live_sum = live_sum + ?, live_sum_sq = live_sum_sq + ?
                WHERE metric = 'psi' AND age_group = ?
                """,
                (v, v * v, age_group),
            )
        conn.commit()

    _run_with_retry(_op, retries=2)


# ---------------- USERS ----------------
def check_username_available(username: str) -> bool:
    def _op(conn):
        cur = conn.cursor()
        cur.execute("SELECT 1 FROM users WHERE LOWER(username) = LOWER(?)", (username.strip(),))
        return cur.fetchone() is None

    return _run_with_retry(_op, retries=2)


def register_user(username: str, city: str, age: int = 22, password: str = "", country: str = "Türkiye"):
    username = username.strip()
    city = city.strip()
    age = max(10, min(100, int(age)))
    age_group = get_age_group(age)
    country = country.strip() or "Türkiye"
    pw_hash = _hash_password(password) if password else ""
    now = datetime.now(timezone.utc).isoformat()

    def _op(conn):
        cur = conn.cursor()
        try:
            cur.execute("SELECT 1 FROM users WHERE LOWER(username) = LOWER(?)", (username,))
            if cur.fetchone():
                return None
            cur.execute(
                "INSERT INTO users (username, password_hash, city, country, age, age_group, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (username, pw_hash, city, country, age, age_group, now),
            )
            user_id = cur.lastrowid
            conn.commit()
            return {"id": user_id, "username": username, "city": city, "country": country, "age": age, "age_group": age_group, "leaderboard_mode": "public"}
        except Exception as e:
            if isinstance(e, sqlite3.IntegrityError) or "unique" in str(e).lower():
                conn.rollback()
                return None
            raise

    return _run_with_retry(_op, retries=2)


def login_user(username: str, password: str):
    def _op(conn):
        cur = conn.cursor()
        cur.execute(
            "SELECT id, username, password_hash, city, country, age, age_group, COALESCE(leaderboard_mode, 'public') AS leaderboard_mode, created_at FROM users WHERE LOWER(username) = LOWER(?)",
            (username.strip(),),
        )
        row = cur.fetchone()
        if not row:
            return None
        ok, needs_rehash = _verify_password(password, row["password_hash"])
        if not ok:
            return False
        if needs_rehash:
            new_hash = _hash_password(password)
            cur.execute("UPDATE users SET password_hash = ? WHERE id = ?", (new_hash, row["id"]))
            conn.commit()
        return {
            "id": row["id"],
            "username": row["username"],
            "city": row["city"],
            "country": row["country"],
            "age": row["age"],
            "age_group": row["age_group"],
            "leaderboard_mode": row["leaderboard_mode"],
        }

    return _run_with_retry(_op, retries=2)


def get_user(user_id: int):
    def _op(conn):
        cur = conn.cursor()
        cur.execute("SELECT id, username, city, country, age, age_group, COALESCE(leaderboard_mode, 'public') AS leaderboard_mode, created_at FROM users WHERE id = ?", (user_id,))
        row = cur.fetchone()
        return dict(row) if row else None

    return _run_with_retry(_op, retries=2)


VALID_LEADERBOARD_MODES = ("public", "anonymous", "hidden")


def update_leaderboard_mode(user_id: int, mode: str):
    if mode not in VALID_LEADERBOARD_MODES:
        raise ValueError("Geçersiz gizlilik seçeneği.")

    def _op(conn):
        cur = conn.cursor()
        cur.execute("UPDATE users SET leaderboard_mode = ? WHERE id = ?", (mode, user_id))
        conn.commit()
        cur.execute(
            "SELECT id, username, city, country, age, age_group, COALESCE(leaderboard_mode, 'public') AS leaderboard_mode, created_at FROM users WHERE id = ?",
            (user_id,),
        )
        row = cur.fetchone()
        return dict(row) if row else None

    return _run_with_retry(_op, retries=2)


def delete_user_account(user_id: int, password: str) -> bool:
    """Verify password and permanently delete user, sessions, and all attempts."""
    def _op(conn):
        cur = conn.cursor()
        cur.execute("SELECT id, password_hash FROM users WHERE id = ?", (user_id,))
        row = cur.fetchone()
        if not row:
            return False
        ok, _ = _verify_password(password, row["password_hash"])
        if not ok:
            return False
        cur.execute("DELETE FROM sessions WHERE user_id = ?", (user_id,))
        cur.execute("DELETE FROM attempts WHERE user_id = ?", (user_id,))
        cur.execute("DELETE FROM users WHERE id = ?", (user_id,))
        conn.commit()
        return True

    return _run_with_retry(_op, retries=2)


# ---------------- ATTEMPTS & LEADERBOARD ----------------
def get_test_completion_counts() -> dict[str, int]:
    def _op(conn):
        cur = conn.cursor()
        cur.execute("SELECT test_id, COUNT(*) AS cnt FROM attempts GROUP BY test_id")
        return {r["test_id"]: int(r["cnt"]) for r in cur.fetchall()}

    return _run_with_retry(_op, retries=2)


def _compute_unique_rankings(cur, test_id: str, user_id: int, city: str) -> dict:
    """Compute world & city rank/total based on each participant's BEST attempt on this test."""
    cur.execute(
        """
        WITH best AS (
            SELECT
                a.user_id,
                a.id AS attempt_id,
                a.iq_score,
                a.duration_seconds,
                u.city,
                ROW_NUMBER() OVER (
                    PARTITION BY a.user_id
                    ORDER BY a.iq_score DESC, a.duration_seconds ASC, a.id ASC
                ) AS rn
            FROM attempts a
            JOIN users u ON u.id = a.user_id
            WHERE a.test_id = ?
        ),
        top_per_user AS (
            SELECT user_id, attempt_id, iq_score, duration_seconds, city
            FROM best
            WHERE rn = 1
        )
        SELECT
            (SELECT COUNT(*) FROM top_per_user) AS world_total,
            (SELECT COUNT(*) FROM top_per_user t
             WHERE t.iq_score > me.iq_score
                OR (t.iq_score = me.iq_score AND t.duration_seconds < me.duration_seconds)
                OR (t.iq_score = me.iq_score AND t.duration_seconds = me.duration_seconds AND t.attempt_id < me.attempt_id)
            ) + 1 AS world_rank,
            (SELECT COUNT(*) FROM top_per_user WHERE LOWER(city) = LOWER(?)) AS city_total,
            (SELECT COUNT(*) FROM top_per_user t
             WHERE LOWER(t.city) = LOWER(?)
               AND (
                   t.iq_score > me.iq_score
                   OR (t.iq_score = me.iq_score AND t.duration_seconds < me.duration_seconds)
                   OR (t.iq_score = me.iq_score AND t.duration_seconds = me.duration_seconds AND t.attempt_id < me.attempt_id)
               )
            ) + 1 AS city_rank
        FROM top_per_user me
        WHERE me.user_id = ?
        """,
        (test_id, city, city, user_id),
    )
    row = cur.fetchone()
    if not row:
        return {"world_rank": 1, "world_total": 1, "city_rank": 1, "city_total": 1, "city": city}
    return {
        "world_rank": int(row["world_rank"]),
        "world_total": int(row["world_total"]),
        "city_rank": int(row["city_rank"]),
        "city_total": int(row["city_total"]),
        "city": city,
    }
def save_attempt_and_get_rankings(
    user_id: int,
    test_id: str,
    test_name: str,
    raw_score: int,
    total_questions: int,
    weighted_score: float,
    max_weighted_score: float,
    iq_score: int,
    percentile: float,
    classification: str,
    duration_seconds: int,
    domain_breakdown_json: str,
) -> tuple[int, dict]:
    """Atomically save attempt and compute rankings in a SINGLE database connection."""
    now = datetime.now(timezone.utc).isoformat()

    def _op(conn):
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO attempts (
                user_id, test_id, test_name, raw_score, total_questions,
                weighted_score, max_weighted_score, iq_score, percentile,
                classification, duration_seconds, domain_breakdown, completed_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id, test_id, test_name, raw_score, total_questions,
                weighted_score, max_weighted_score, iq_score, percentile,
                classification, duration_seconds, domain_breakdown_json, now,
            ),
        )
        attempt_id = cur.lastrowid
        conn.commit()

        cur.execute("SELECT city FROM users WHERE id = ?", (user_id,))
        u_row = cur.fetchone()
        city = u_row["city"] if u_row else ""
        rankings = _compute_unique_rankings(cur, test_id, user_id, city)
        return attempt_id, rankings

    return _run_with_retry(_op, retries=2)


def save_attempt(
    user_id: int,
    test_id: str,
    test_name: str,
    raw_score: int,
    total_questions: int,
    weighted_score: float,
    max_weighted_score: float,
    iq_score: int,
    percentile: float,
    classification: str,
    duration_seconds: int,
    domain_breakdown_json: str,
):
    attempt_id, _ = save_attempt_and_get_rankings(
        user_id, test_id, test_name, raw_score, total_questions,
        weighted_score, max_weighted_score, iq_score, percentile,
        classification, duration_seconds, domain_breakdown_json,
    )
    return attempt_id


def get_rankings_for_attempt(attempt_id: int):
    def _op(conn):
        cur = conn.cursor()
        cur.execute("""
            SELECT a.user_id, a.test_id, u.city
            FROM attempts a
            JOIN users u ON u.id = a.user_id
            WHERE a.id = ?
        """, (attempt_id,))
        target = cur.fetchone()
        if not target:
            return None
        return _compute_unique_rankings(cur, target["test_id"], target["user_id"], target["city"])

    return _run_with_retry(_op, retries=2)


def get_leaderboard(test_id: str = "all", city: str = "", limit: int = 100):
    def _op(conn):
        cur = conn.cursor()
        where_clauses = ["COALESCE(u.leaderboard_mode, 'public') != 'hidden'"]
        params = []
        is_all = (not test_id or test_id == "all")
        if not is_all:
            where_clauses.append("a.test_id = ?")
            params.append(test_id)
        if city and city.strip():
            where_clauses.append("LOWER(u.city) = LOWER(?)")
            params.append(city.strip())
        where_sql = "WHERE " + " AND ".join(where_clauses)

        part_col = "a.user_id, a.test_id"
        rank_order = (
            "a.percentile DESC, a.iq_score DESC, a.duration_seconds ASC, a.id ASC"
            if is_all
            else "a.iq_score DESC, a.duration_seconds ASC, a.id ASC"
        )
        final_order = (
            "percentile DESC, iq_score DESC, duration_seconds ASC, attempt_id ASC"
            if is_all
            else "iq_score DESC, duration_seconds ASC, attempt_id ASC"
        )

        cur.execute(f"""
            SELECT COUNT(DISTINCT a.user_id) AS total
            FROM attempts a
            JOIN users u ON u.id = a.user_id
            {where_sql}
        """, params)
        total_participants = cur.fetchone()["total"]

        cur.execute(f"""
            WITH best_attempts AS (
                SELECT
                    a.id AS attempt_id,
                    CASE WHEN COALESCE(u.leaderboard_mode, 'public') = 'anonymous' THEN 'Anonim' ELSE u.username END AS username,
                    u.city,
                    u.age_group,
                    u.country,
                    a.test_id,
                    a.test_name,
                    a.iq_score,
                    a.percentile,
                    a.classification,
                    a.raw_score,
                    a.total_questions,
                    a.duration_seconds,
                    a.completed_at,
                    ROW_NUMBER() OVER (PARTITION BY {part_col} ORDER BY {rank_order}) AS rn
                FROM attempts a
                JOIN users u ON u.id = a.user_id
                {where_sql}
            )
            SELECT
                attempt_id, username, city, age_group, country,
                test_id, test_name, iq_score, percentile, classification,
                raw_score, total_questions, duration_seconds, completed_at
            FROM best_attempts
            WHERE rn = 1
            ORDER BY {final_order}
            LIMIT ?
        """, params + [limit])
        rows = [dict(r) for r in cur.fetchall()]

        cur.execute("""
            SELECT DISTINCT u.city
            FROM attempts a
            JOIN users u ON u.id = a.user_id
            ORDER BY u.city ASC
        """)
        cities = [r["city"] for r in cur.fetchall()]

        return {
            "total_participants": total_participants,
            "entries": rows,
            "cities": cities,
        }

    return _run_with_retry(_op, retries=2)
