import sqlite3

DB = "db.sqlite"

def _init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    # Ensure the coins table exists with the correct schema
    c.execute("""
        CREATE TABLE IF NOT EXISTS coins (
            user_id INTEGER PRIMARY KEY,
            coins INTEGER DEFAULT 100
        )
    """)
    # Check if the coins column exists and has the correct default
    c.execute("PRAGMA table_info(coins)")
    columns = {row[1]: row for row in c.fetchall()}
    if 'coins' not in columns or columns['coins'][2].upper() != 'INTEGER':
        print("[ERROR] The 'coins' table schema is incorrect. Please delete db.sqlite and restart the bot to rebuild the database.")
        exit(1)
    conn.commit()
    conn.close()

def get_coins(user_id):
    _init_db()
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT coins FROM coins WHERE user_id=?", (user_id,))
    row = c.fetchone()
    if not row:
        # Auto-create user with default coins if not present
        c.execute("INSERT INTO coins (user_id, coins) VALUES (?, 100)", (user_id,))
        conn.commit()
        conn.close()
        return 100
    conn.close()
    return row[0]

def get_user_coins(user_id):
    return get_coins(user_id)

def set_coins(user_id, amount):
    _init_db()
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("INSERT OR REPLACE INTO coins (user_id, coins) VALUES (?, ?)", (user_id, amount))
    conn.commit()
    conn.close()

def add_coins(user_id, amount):
    coins = get_coins(user_id)
    set_coins(user_id, coins + amount)

def deduct_coins(user_id, amount):
    coins = get_coins(user_id)
    if coins < amount:
        return False
    set_coins(user_id, coins - amount)
    return True