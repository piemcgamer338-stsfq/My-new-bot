import aiosqlite
from config import DATABASE_PATH, STARTING_BALANCE

class Database:
    def __init__(self): self.path = DATABASE_PATH

    async def init(self):
        async with aiosqlite.connect(self.path) as db:
            await db.executescript('''
            PRAGMA journal_mode=WAL;
            CREATE TABLE IF NOT EXISTS users(
                user_id INTEGER PRIMARY KEY, balance REAL NOT NULL DEFAULT 10.00,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE IF NOT EXISTS transactions(
                id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
                kind TEXT NOT NULL, amount REAL NOT NULL, note TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE IF NOT EXISTS game_history(
                id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
                game TEXT NOT NULL, bet REAL NOT NULL, result TEXT NOT NULL,
                payout REAL NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE IF NOT EXISTS active_games(
                user_id INTEGER PRIMARY KEY, game TEXT NOT NULL, message_id INTEGER,
                channel_id INTEGER, started_at TEXT DEFAULT CURRENT_TIMESTAMP);
            ''')
            await db.commit()

    async def ensure_user(self, uid):
        async with aiosqlite.connect(self.path) as db:
            await db.execute('INSERT OR IGNORE INTO users(user_id,balance) VALUES(?,?)',(uid,STARTING_BALANCE))
            await db.commit()

    async def balance(self, uid):
        await self.ensure_user(uid)
        async with aiosqlite.connect(self.path) as db:
            cur=await db.execute('SELECT balance FROM users WHERE user_id=?',(uid,)); row=await cur.fetchone()
            return round(row[0],2)

    async def change_balance(self, uid, delta, kind, note=''):
        await self.ensure_user(uid)
        async with aiosqlite.connect(self.path) as db:
            await db.execute('BEGIN IMMEDIATE')
            cur=await db.execute('SELECT balance FROM users WHERE user_id=?',(uid,)); bal=(await cur.fetchone())[0]
            new=round(bal+delta,2)
            if new < -0.000001:
                await db.rollback(); return None
            await db.execute('UPDATE users SET balance=? WHERE user_id=?',(new,uid))
            await db.execute('INSERT INTO transactions(user_id,kind,amount,note) VALUES(?,?,?,?)',(uid,kind,round(delta,2),note))
            await db.commit(); return new

    async def record_game(self, uid, game, bet, result, payout):
        async with aiosqlite.connect(self.path) as db:
            await db.execute('INSERT INTO game_history(user_id,game,bet,result,payout) VALUES(?,?,?,?,?)',(uid,game,bet,result,payout))
            await db.commit()

    async def history(self, uid, limit=10):
        async with aiosqlite.connect(self.path) as db:
            cur=await db.execute('SELECT game,bet,result,payout,created_at FROM game_history WHERE user_id=? ORDER BY id DESC LIMIT ?',(uid,limit))
            return await cur.fetchall()

    async def transactions(self, uid, limit=10):
        async with aiosqlite.connect(self.path) as db:
            cur=await db.execute('SELECT kind,amount,note,created_at FROM transactions WHERE user_id=? ORDER BY id DESC LIMIT ?',(uid,limit))
            return await cur.fetchall()

    async def lock_game(self, uid, game):
        async with aiosqlite.connect(self.path) as db:
            try:
                await db.execute('INSERT INTO active_games(user_id,game) VALUES(?,?)',(uid,game)); await db.commit(); return True
            except aiosqlite.IntegrityError: return False

    async def set_game_message(self, uid, message_id, channel_id):
        async with aiosqlite.connect(self.path) as db:
            await db.execute('UPDATE active_games SET message_id=?,channel_id=? WHERE user_id=?',(message_id,channel_id,uid)); await db.commit()

    async def unlock_game(self, uid):
        async with aiosqlite.connect(self.path) as db:
            await db.execute('DELETE FROM active_games WHERE user_id=?',(uid,)); await db.commit()

    async def active_game(self, uid):
        async with aiosqlite.connect(self.path) as db:
            cur=await db.execute('SELECT game,message_id,channel_id FROM active_games WHERE user_id=?',(uid,)); return await cur.fetchone()

db=Database()
