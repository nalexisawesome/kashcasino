import sqlite3
import time

DB = "db.sqlite"

def _init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            last_claimed INTEGER DEFAULT 0
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS user_stats (
            user_id INTEGER PRIMARY KEY,
            games_played INTEGER DEFAULT 0,
            wins INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()

def register_user(user_id, username):
    _init_db()
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("INSERT OR IGNORE INTO users (user_id, username) VALUES (?, ?)", (user_id, username))
    if username:
        c.execute("UPDATE users SET username=? WHERE user_id=?", (username, user_id))
    c.execute("INSERT OR IGNORE INTO user_stats (user_id) VALUES (?)", (user_id,))
    conn.commit()
    conn.close()

def get_profile(user_id):
    _init_db()
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT user_id, username FROM users WHERE user_id=?", (user_id,))
    row = c.fetchone()
    conn.close()
    if row:
        return {"user_id": row[0], "username": row[1]}
    return None

def increment_games_played(user_id):
    _init_db()
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("UPDATE user_stats SET games_played = games_played + 1 WHERE user_id=?", (user_id,))
    conn.commit()
    conn.close()

def increment_wins(user_id):
    _init_db()
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("UPDATE user_stats SET wins = wins + 1 WHERE user_id=?", (user_id,))
    conn.commit()
    conn.close()

def get_leaderboard():
    _init_db()
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT users.username, user_stats.wins FROM user_stats JOIN users ON user_stats.user_id = users.user_id ORDER BY user_stats.wins DESC, users.username ASC LIMIT 5")
    rows = c.fetchall()
    conn.close()
    return rows

def can_claim_daily(user_id):
    _init_db()
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT last_claimed FROM users WHERE user_id=?", (user_id,))
    row = c.fetchone()
    now = int(time.time())
    if not row or row[0] == 0 or now - row[0] >= 86400:
        conn.close()
        return True
    conn.close()
    return False

def claim_daily(user_id):
    _init_db()
    now = int(time.time())
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("UPDATE users SET last_claimed=? WHERE user_id=?", (now, user_id))
    conn.commit()
    conn.close()