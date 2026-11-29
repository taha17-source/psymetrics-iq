import hashlib
import math
import os
import secrets
import sqlite3
from datetime import datetime, timezone

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "iq_platform.db")
DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()

AGE_GROUPS = [
    ("14-17", 14, 17),
    ("18-24", 18, 24),
    ("25-34", 25, 34),
    ("35-44", 35, 44),
    ("45-54", 45, 54),
    ("55-64", 55, 64),
    ("65+",   65, 120),
]

# Published literature priors (prior_n = 25 pseudo-observations so system never starts from 0,
# and smoothly shifts to live platform norms as real participants accumulate).
INITIAL_AGE_NORMS = [
    # (metric, age_group, prior_mean, prior_sd, prior_n)
    # PSI: 60-second Digit-Symbol Coding net correct (scaled from NHANES / WAIS-R DSST age curve)
    ("psi", "14-17", 38.0, 9.0, 25),
    ("psi", "18-24", 46.0, 9.0, 25),
    ("psi", "25-34", 45.0, 9.0, 25),
    ("psi", "35-44", 41.0, 9.0, 25),
    ("psi", "45-54", 37.0, 9.0, 25),
    ("psi", "55-64", 33.0, 8.5, 25),
    ("psi", "65+",   28.0, 8.0, 25),
    # WMI: 8-trial Forward(4-7) + Backward(4-7) Digit Span passed count
    ("wmi", "14-17", 4.3, 1.35, 25),
    ("wmi", "18-24", 4.8, 1.35, 25),
    ("wmi", "25-34", 4.7, 1.35, 25),
    ("wmi", "35-44", 4.4, 1.35, 25),
    ("wmi", "45-54", 4.1, 1.35, 25),
    ("wmi", "55-64", 3.8, 1.35, 25),
    ("wmi", "65+",   3.4, 1.35, 25),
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
        if is_insert and "INTO users" in q or (is_insert and "INTO attempts" in q):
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


def get_connection():
    if DATABASE_URL:
        import psycopg2
        url = DATABASE_URL.replace("postgres://", "postgresql://", 1)
        return _PgConnWrap(psycopg2.connect(url))
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.create_collation("TR_NOCASE", lambda a, b: 0 if _tr_fold(a) == _tr_fold(b) else (-1 if _tr_fold(a) < _tr_fold(b) else 1))
    return conn


def init_db():
    conn = get_connection()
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
                created_at TEXT NOT NULL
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
                created_at TEXT NOT NULL
            );
        """)

        # Backward-compatible migration if existing DB lacks age or password_hash columns
        cur.execute("PRAGMA table_info(users)")
        cols = {r["name"] for r in cur.fetchall()}
        if "age" not in cols:
            cur.execute("ALTER TABLE users ADD COLUMN age INTEGER NOT NULL DEFAULT 22")
        if "age_group" not in cols:
            cur.execute("ALTER TABLE users ADD COLUMN age_group TEXT NOT NULL DEFAULT '18-24'")
        if "password_hash" not in cols:
            cur.execute("ALTER TABLE users ADD COLUMN password_hash TEXT NOT NULL DEFAULT ''")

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

    # Seed literature priors (and sync prior_mean/prior_sd if live_n == 0)
    for metric, ag, pm, psd, pn in INITIAL_AGE_NORMS:
        cur.execute(
            """
            INSERT INTO age_norms (metric, age_group, prior_mean, prior_sd, prior_n)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(metric, age_group) DO UPDATE SET
                prior_mean = CASE WHEN age_norms.live_n = 0 THEN excluded.prior_mean ELSE age_norms.prior_mean END,
                prior_sd   = CASE WHEN age_norms.live_n = 0 THEN excluded.prior_sd   ELSE age_norms.prior_sd   END
            """,
            (metric, ag, pm, psd, pn),
        )

    cur.execute("CREATE INDEX IF NOT EXISTS idx_attempts_test_iq ON attempts(test_id, iq_score DESC, duration_seconds ASC);")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_users_city ON users(city COLLATE NOCASE);")

    conn.commit()
    conn.close()


def get_effective_age_norm(metric: str, age_group: str) -> dict:
    """Bayesian blend of literature prior + live platform observations."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM age_norms WHERE metric = ? AND age_group = ?", (metric, age_group))
    row = cur.fetchone()
    conn.close()
    if not row:
        return {"mean": 40.0, "sd": 9.0, "live_n": 0, "prior_n": 25}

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

    # Smooth Bayesian ramp capped at 50% live weight so literature norm always remains >=50% anchor
    w_live = min(0.50, ln / (ln + float(pn)))
    w_prior = 1.0 - w_live

    eff_mean = w_prior * pm + w_live * live_mean
    # Minimum SD floor prevents ZeroDivisionError even if all live users score identically
    min_sd = 0.6 if metric == "wmi" else 3.0
    eff_sd = max(min_sd, math.sqrt(w_prior * (psd ** 2) + w_live * (live_sd ** 2)))

    return {
        "mean": round(eff_mean, 3),
        "sd": round(eff_sd, 3),
        "live_n": ln,
        "prior_n": pn,
        "live_weight": round(w_live * 100, 1),
    }


def update_age_norm(metric: str, age_group: str, value: float):
    conn = get_connection()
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
    conn.close()


def get_all_item_stats() -> dict:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT question_id, attempts_count, correct_count FROM item_stats")
    out = {r["question_id"]: {"attempts": r["attempts_count"], "correct": r["correct_count"]} for r in cur.fetchall()}
    conn.close()
    return out


def update_item_stats(outcomes: list[tuple[str, bool]]):
    if not outcomes:
        return
    conn = get_connection()
    cur = conn.cursor()
    for qid, is_correct in outcomes:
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
    conn.close()


def check_username_available(username: str) -> bool:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM users WHERE username = ? COLLATE NOCASE", (username.strip(),))
    row = cur.fetchone()
    conn.close()
    return row is None


def _hash_password(password: str, salt: str | None = None) -> str:
    salt = salt or secrets.token_hex(12)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 60000)
    return f"{salt}${dk.hex()}"


def _verify_password(password: str, stored_hash: str) -> bool:
    if not stored_hash or "$" not in stored_hash:
        return False
    salt, expected = stored_hash.split("$", 1)
    actual = _hash_password(password, salt).split("$", 1)[1]
    return secrets.compare_digest(actual, expected)


def register_user(username: str, city: str, age: int = 22, password: str = "", country: str = "Türkiye"):
    username = username.strip()
    city = city.strip()
    age = max(10, min(100, int(age)))
    age_group = get_age_group(age)
    country = country.strip() or "Türkiye"
    pw_hash = _hash_password(password) if password else ""
    now = datetime.now(timezone.utc).isoformat()
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO users (username, password_hash, city, country, age, age_group, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (username, pw_hash, city, country, age, age_group, now),
        )
        user_id = cur.lastrowid
        conn.commit()
        return {"id": user_id, "username": username, "city": city, "country": country, "age": age, "age_group": age_group}
    except Exception as e:
        if isinstance(e, sqlite3.IntegrityError) or "unique" in str(e).lower():
            return None
        raise
    finally:
        conn.close()


def login_user(username: str, password: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT id, username, password_hash, city, country, age, age_group, created_at FROM users WHERE username = ? COLLATE NOCASE",
        (username.strip(),),
    )
    row = cur.fetchone()
    conn.close()
    if not row:
        return None
    if not _verify_password(password, row["password_hash"]):
        return False
    return {
        "id": row["id"],
        "username": row["username"],
        "city": row["city"],
        "country": row["country"],
        "age": row["age"],
        "age_group": row["age_group"],
    }


def get_user(user_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, username, city, country, age, age_group, created_at FROM users WHERE id = ?", (user_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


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
    now = datetime.now(timezone.utc).isoformat()
    conn = get_connection()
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
    conn.close()
    return attempt_id


def get_rankings_for_attempt(attempt_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT a.id, a.test_id, a.iq_score, a.duration_seconds, u.city, u.username
        FROM attempts a
        JOIN users u ON u.id = a.user_id
        WHERE a.id = ?
    """, (attempt_id,))
    target = cur.fetchone()
    if not target:
        conn.close()
        return None

    test_id = target["test_id"]
    iq = target["iq_score"]
    dur = target["duration_seconds"]
    city = target["city"]

    cur.execute("SELECT COUNT(*) AS cnt FROM attempts WHERE test_id = ?", (test_id,))
    world_total = cur.fetchone()["cnt"]

    cur.execute("""
        SELECT COUNT(*) AS better
        FROM attempts
        WHERE test_id = ?
          AND (iq_score > ? OR (iq_score = ? AND duration_seconds < ?) OR (iq_score = ? AND duration_seconds = ? AND id < ?))
    """, (test_id, iq, iq, dur, iq, dur, attempt_id))
    world_rank = cur.fetchone()["better"] + 1

    cur.execute("""
        SELECT COUNT(*) AS cnt
        FROM attempts a
        JOIN users u ON u.id = a.user_id
        WHERE a.test_id = ? AND u.city = ? COLLATE TR_NOCASE
    """, (test_id, city))
    city_total = cur.fetchone()["cnt"]

    cur.execute("""
        SELECT COUNT(*) AS better
        FROM attempts a
        JOIN users u ON u.id = a.user_id
        WHERE a.test_id = ? AND u.city = ? COLLATE TR_NOCASE
          AND (a.iq_score > ? OR (a.iq_score = ? AND a.duration_seconds < ?) OR (a.iq_score = ? AND a.duration_seconds = ? AND a.id < ?))
    """, (test_id, city, iq, iq, dur, iq, dur, attempt_id))
    city_rank = cur.fetchone()["better"] + 1

    conn.close()
    return {
        "world_rank": world_rank,
        "world_total": world_total,
        "city_rank": city_rank,
        "city_total": city_total,
        "city": city,
    }


def get_leaderboard(test_id: str = "all", city: str = "", limit: int = 100):
    conn = get_connection()
    cur = conn.cursor()

    where_clauses = []
    params = []

    if test_id and test_id != "all":
        where_clauses.append("a.test_id = ?")
        params.append(test_id)

    if city and city.strip():
        where_clauses.append("u.city = ? COLLATE TR_NOCASE")
        params.append(city.strip())

    where_sql = ("WHERE " + " AND ".join(where_clauses)) if where_clauses else ""

    cur.execute(f"""
        SELECT COUNT(*) AS total
        FROM attempts a
        JOIN users u ON u.id = a.user_id
        {where_sql}
    """, params)
    total_participants = cur.fetchone()["total"]

    order_sql = "a.percentile DESC, a.iq_score DESC, a.duration_seconds ASC, a.id ASC" if (not test_id or test_id == "all") else "a.iq_score DESC, a.duration_seconds ASC, a.id ASC"

    cur.execute(f"""
        SELECT
            a.id AS attempt_id,
            u.username,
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
            a.completed_at
        FROM attempts a
        JOIN users u ON u.id = a.user_id
        {where_sql}
        ORDER BY {order_sql}
        LIMIT ?
    """, params + [limit])

    rows = [dict(r) for r in cur.fetchall()]

    cur.execute("""
        SELECT DISTINCT u.city
        FROM attempts a
        JOIN users u ON u.id = a.user_id
        ORDER BY u.city COLLATE NOCASE ASC
    """)
    cities = [r["city"] for r in cur.fetchall()]

    conn.close()
    return {
        "total_participants": total_participants,
        "entries": rows,
        "cities": cities,
    }