import asyncpg, uuid
# Time stamp
from datetime import datetime, timezone
# Logger
from loggers import SystemLogger
from app.core.exceptions import PostgresConnectionError

class PostgresClient:
    def __init__(self,
                 user :str,
                 password :str,
                 database :str,
                 host :str,
                 port :str,
                 **kwargs):
        # Init
        self._user = user
        self._password = password
        self._database = database
        self._host = host
        self._port = port
        self._conn = None

    async def _connect_postgres(self,
                                **kwargs):
        """Return PostgresDB connection"""
        try:
            self._conn = await asyncpg.connect(user = self._user,
                                               password = self._password,
                                               database = self._database,
                                               host = self._host,
                                               port = self._port,
                                               **kwargs)
            SystemLogger.info("✅ Postgres connection OK")
        except PostgresConnectionError as e:
            SystemLogger.info("❌ Failed to connect to PostgreSQL:", e)

    async def create_schema(self):
        # Define the schema (tables, constraints, etc.)
        schema_creation_sql = '''
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    user_id TEXT NOT NULL UNIQUE,
                    citizen_id TEXT NOT NULL UNIQUE,
                    access_key TEXT NOT NULL UNIQUE,
                    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
                );
                '''
        # Execute the schema creation SQL
        await self._conn.execute(schema_creation_sql)

    async def check_citizen_exist(self,
                                  hashed_citizen_id :str) -> bool:
        # Check existence
        result = await self._conn.fetchval("SELECT 1 FROM users WHERE citizen_id = $1", hashed_citizen_id)
        return True if result else False

    async def check_access_key_exist(self,
                                     access_key :str) -> bool:
        # Check existence
        result = await self._conn.fetchval("SELECT 1 FROM users WHERE access_key = $1", access_key)
        return True if result else False

    async def register_user(self,
                            citizen_id: str,
                            access_key :str):
        """Register new user into database"""
        # Define user id
        user_id = f"user_{uuid.uuid4().hex[:12]}"
        # Define created_at
        created_at = datetime.utcnow().replace(tzinfo=timezone.utc)

        # Execute inserting command
        await self._conn.execute(
            "INSERT INTO users (user_id, citizen_id, access_key, created_at) VALUES ($1, $2, $3, $4)",
            user_id, citizen_id, access_key, created_at
        )
        return {"message": "User registered successfully"}