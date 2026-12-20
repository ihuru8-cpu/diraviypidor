
import aiosqlite
from datetime import datetime, timedelta
import logging

DATABASE_NAME = 'database.db'
logger = logging.getLogger(__name__)  # Получаем логгер для модуля

class User:
    def __init__(self, user_id, worker, is_worker):
        self.user_id = user_id
        self.worker = worker
        self.is_worker = is_worker

class Mamont:
    def __init__(self, unique_id, user_id, online, steal_key):
        self.unique_id = unique_id
        self.user_id = user_id
        self.online = online
        self.steal_key = steal_key

async def init_db():
    try:
        async with aiosqlite.connect(DATABASE_NAME) as db:
            await db.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    worker TEXT,
                    is_worker BOOLEAN NOT NULL DEFAULT 0,
                    join_date DATETIME DEFAULT (STRFTIME('%Y-%m-%d %H:%M:%f', 'NOW'))
                )
            ''')
            await db.execute('''
                CREATE TABLE IF NOT EXISTS mamonts (
                    unique_id TEXT PRIMARY KEY,
                    user_id INTEGER,
                    online BOOLEAN NOT NULL DEFAULT 0,
                    steal_key TEXT NOT NULL
                )
            ''')
            await db.execute('''
                CREATE TABLE IF NOT EXISTS stolen_nft (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    unique_id TEXT,
                    timestamp DATETIME DEFAULT (STRFTIME('%Y-%m-%d %H:%M:%f', 'NOW'))
                )
            ''')
            await db.commit()
        logger.info("Инициализация базы данных завершена")
    except aiosqlite.Error as e:
        logger.error(f"Ошибка при инициализации базы данных: {e}")


async def add_user(user_id, is_worker=False, worker="Неизвестный"):
    try:
        async with aiosqlite.connect(DATABASE_NAME) as db:
            await db.execute('INSERT INTO users (user_id, is_worker, worker) VALUES (?, ?, ?)', (user_id, is_worker, worker))
            await db.commit()
        logger.info(f"Добавлен пользователь с user_id: {user_id}")
    except aiosqlite.Error as e:
        logger.error(f"Ошибка при добавлении пользователя с user_id: {user_id}: {e}")

async def is_user_exists(user_id):
    try:
        async with aiosqlite.connect(DATABASE_NAME) as db:
            async with db.execute('SELECT 1 FROM users WHERE user_id = ?', (user_id,)) as cursor:
                return await cursor.fetchone() is not None
    except aiosqlite.Error as e:
        logger.error(f"Ошибка при проверке существования пользователя с user_id: {user_id}: {e}")
        return False

async def set_worker(user_id, is_worker):
    try:
        async with aiosqlite.connect(DATABASE_NAME) as db:
            await db.execute('UPDATE users SET is_worker = ? WHERE user_id = ?', (is_worker, user_id))
            await db.commit()
        logger.info(f"Обновлен статус worker пользователя с user_id: {user_id} на {is_worker}")
    except aiosqlite.Error as e:
        logger.error(f"Ошибка при обновлении статуса worker пользователя с user_id: {user_id}: {e}")

async def add_mamont(unique_id, user_id, steal_key):
    try:
        async with aiosqlite.connect(DATABASE_NAME) as db:
            await db.execute('INSERT INTO mamonts (unique_id, user_id, steal_key) VALUES (?, ?, ?)', (unique_id, user_id, steal_key))
            await db.commit()
        logger.info(f"Добавлен mamont с unique_id: {unique_id}")
    except aiosqlite.Error as e:
        logger.error(f"Ошибка при добавлении mamont с unique_id: {unique_id}: {e}")

async def is_mamont_exists(unique_id):
    try:
        async with aiosqlite.connect(DATABASE_NAME) as db:
            async with db.execute('SELECT 1 FROM mamonts WHERE unique_id = ?', (unique_id,)) as cursor:
                return await cursor.fetchone() is not None
    except aiosqlite.Error as e:
        logger.error(f"Ошибка при проверке существования mamont с unique_id: {unique_id}: {e}")
        return False

async def del_mamont(unique_id):
    try:
        async with aiosqlite.connect(DATABASE_NAME) as db:
            await db.execute('DELETE FROM mamonts WHERE unique_id = ?', (unique_id,))
            await db.commit()
        logger.info(f"Удален mamont с unique_id: {unique_id}")
    except aiosqlite.Error as e:
        logger.error(f"Ошибка при удалении mamont с unique_id: {unique_id}: {e}")

async def update_key_mamont(unique_id, steal_key):
    try:
        async with aiosqlite.connect(DATABASE_NAME) as db:
            await db.execute('UPDATE mamonts SET steal_key = ? WHERE unique_id = ?', (steal_key, unique_id))
            await db.commit()
        logger.info(f"Обновлен steal_key mamont с unique_id: {unique_id}")
    except aiosqlite.Error as e:
        logger.error(f"Ошибка при обновлении steal_key mamont с unique_id: {unique_id}: {e}")

async def update_mamont(unique_id, online):
    try:
        async with aiosqlite.connect(DATABASE_NAME) as db:
            await db.execute('UPDATE mamonts SET online = ? WHERE unique_id = ?', (online, unique_id))
            await db.commit()
        logger.info(f"Обновлен статус online mamont с unique_id: {unique_id} на {online}")
    except aiosqlite.Error as e:
        logger.error(f"Ошибка при обновлении статуса online mamont с unique_id: {unique_id}: {e}")

async def is_steal_key_valid(unique_id, steal_key):
    try:
        async with aiosqlite.connect(DATABASE_NAME) as db:
            async with db.execute('SELECT 1 FROM mamonts WHERE unique_id = ? AND steal_key = ?', (unique_id, steal_key)) as cursor:
                return await cursor.fetchone() is not None
    except aiosqlite.Error as e:
        logger.error(f"Ошибка при проверке steal_key для mamont с unique_id: {unique_id}: {e}")
        return False

async def get_worker_by_mamont_id(user_id):
    try:
        async with aiosqlite.connect(DATABASE_NAME) as db:
            async with db.execute('SELECT worker FROM users WHERE user_id = ?', (user_id,)) as cursor:
                row = await cursor.fetchone()
                return row[0] if row else None
    except aiosqlite.Error as e:
        logger.error(f"Ошибка при получении worker для user_id: {user_id}: {e}")
        return None

async def log_stolen_nft(unique_id):
    try:
        async with aiosqlite.connect(DATABASE_NAME) as db:
            await db.execute('INSERT INTO stolen_nft (unique_id) VALUES (?)', (unique_id,))
            await db.commit()
        logger.info(f"Записано украденное NFT для unique_id: {unique_id}")
    except aiosqlite.Error as e:
        logger.error(f"Ошибка при записи украденного NFT для unique_id: {unique_id}: {e}")

async def get_total_users():
    try:
        async with aiosqlite.connect(DATABASE_NAME) as db:
            async with db.execute('SELECT COUNT(*) FROM users') as cursor:
                result = await cursor.fetchone()
                return result[0] if result else 0
    except aiosqlite.Error as e:
        logger.error(f"Ошибка при получении общего количества пользователей: {e}")
        return 0

async def get_active_connections():
    try:
        async with aiosqlite.connect(DATABASE_NAME) as db:
            async with db.execute('SELECT COUNT(*) FROM mamonts WHERE online = 1') as cursor:
                result = await cursor.fetchone()
                return result[0] if result else 0
    except aiosqlite.Error as e:
        logger.error(f"Ошибка при получении количества активных подключений: {e}")
        return 0

async def get_total_stolen_nft():
    try:
        async with aiosqlite.connect(DATABASE_NAME) as db:
            async with db.execute('SELECT COUNT(*) FROM stolen_nft') as cursor:
                result = await cursor.fetchone()
                return result[0] if result else 0
    except aiosqlite.Error as e:
        logger.error(f"Ошибка при получении общего количества украденных NFT: {e}")
        return 0

async def get_new_users_today():
    try:
        async with aiosqlite.connect(DATABASE_NAME) as db:
            today = datetime.utcnow().date()
            async with db.execute('SELECT COUNT(*) FROM users WHERE DATE(join_date) = ?', (today,)) as cursor:
                result = await cursor.fetchone()
                return result[0] if result else 0
    except aiosqlite.Error as e:
        logger.error(f"Ошибка при получении количества новых пользователей за сегодня: {e}")
        return 0

async def get_stolen_nft_today():
    try:
        async with aiosqlite.connect(DATABASE_NAME) as db:
            today = datetime.utcnow().date()
            async with db.execute('SELECT COUNT(*) FROM stolen_nft WHERE DATE(timestamp) = ?', (today,)) as cursor:
                result = await cursor.fetchone()
                return result[0] if result else 0
    except aiosqlite.Error as e:
        logger.error(f"Ошибка при получении количества украденных NFT за сегодня: {e}")
        return 0

async def get_stolen_nft_last_week():
    try:
        async with aiosqlite.connect(DATABASE_NAME) as db:
            today = datetime.utcnow().date()
            one_week_ago = today - timedelta(days=7)
            async with db.execute('SELECT COUNT(*) FROM stolen_nft WHERE DATE(timestamp) BETWEEN ? AND ?', (one_week_ago, today,)) as cursor:
                result = await cursor.fetchone()
                return result[0] if result else 0
    except aiosqlite.Error as e:
        logger.error(f"Ошибка при получении количества украденных NFT за последнюю неделю: {e}")
        return 0

async def get_new_users_last_week():
    try:
        async with aiosqlite.connect(DATABASE_NAME) as db:
            today = datetime.utcnow().date()
            one_week_ago = today - timedelta(days=7)
            async with db.execute('SELECT COUNT(*) FROM users WHERE DATE(join_date) BETWEEN ? AND ?', (one_week_ago, today,)) as cursor:
                result = await cursor.fetchone()
                return result[0] if result else 0
    except aiosqlite.Error as e:
        logger.error(f"Ошибка при получении количества новых пользователей за последнюю неделю: {e}")
        return 0

async def get_all_users():
    try:
        async with aiosqlite.connect(DATABASE_NAME) as db:
            async with db.execute('SELECT user_id, worker, is_worker FROM users') as cursor:
                rows = await cursor.fetchall()
                return [User(row[0], row[1], row[2]) for row in rows]
    except aiosqlite.Error as e:
        logger.error(f"Ошибка при получении списка всех пользователей: {e}")
        return []

async def get_all_connections():
    try:
        async with aiosqlite.connect(DATABASE_NAME) as db:
            async with db.execute('SELECT unique_id, user_id, online, steal_key FROM mamonts') as cursor:
                rows = await cursor.fetchall()
                return [Mamont(row[0], row[1], row[2], row[3]) for row in rows]
    except aiosqlite.Error as e:
        logger.error(f"Ошибка при получении списка всех подключений: {e}")
        return []

async def get_connection(unique_id):
    try:
        async with aiosqlite.connect(DATABASE_NAME) as db:
            async with db.execute('SELECT unique_id, user_id, online, steal_key FROM mamonts WHERE unique_id = ?', (unique_id,)) as cursor:
                row = await cursor.fetchone()
                if row:
                    return Mamont(row[0], row[1], row[2], row[3])
            return None
    except aiosqlite.Error as e:
        logger.error(f"Ошибка при получении подключения с unique_id: {unique_id}: {e}")
        return None
