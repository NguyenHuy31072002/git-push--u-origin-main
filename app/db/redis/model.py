# Redis
from redis.asyncio import Redis
# Config
from app.core.config.constants import MAX_TOKENS
# Logger
from loggers import SystemLogger
# Exception
from app.core.exceptions import (RedisConnectionError,
                                 TokenLimitedError,
                                 TokenExpiredError)

class RedisClient(Redis):
    def __init__(self,
                 host :str = "localhost",
                 port :int = 6378,
                 db :int = 0):
        super().__init__(host = host,
                         port = port,
                         db = db)
        # Init
        self._host = host
        self._port = port
        self._db = db

        # Initialize Redis client
        self._redis = Redis(host = self._host,
                            port = self._port,
                            db = self._db,
                            decode_responses=True)

    async def _check_redis_connection(self):
        """
        Check connect from client to Redis
        """
        try:
            response = await self._redis.ping()
            # Check response
            if not response:
                SystemLogger.error("❌ Failed to connect to Redis")
                raise RedisConnectionError()
            # Log while Redis is connected!
            SystemLogger.info("✅ Redis connection OK")
        except Exception as e:
            SystemLogger.error("❌ Failed to connect to Redis")
            raise RedisConnectionError()

    async def insert_token_id(self,
                              key :str,
                              token :str,
                              REDIS_EXPIRE_SECONDS :int):
        """
        Insert token id and its components with expiration time
        """
        # Get set of value corresponding to key
        current_tokens = await self._redis.smembers(f"access:{key}")

        # Check length
        if len(list(current_tokens)) == MAX_TOKENS:
            raise TokenLimitedError(key = key,
                                    max_tokens = MAX_TOKENS)

        # 2. Add new token to set
        await self._redis.sadd(f"access:{key}", token)

        # Check if
        # 3. Add ttl to element
        await self._redis.setex(f"token:{token}",REDIS_EXPIRE_SECONDS, key)

    async def validate_token_id(self,
                                key: str) -> bool:
        """Validate the token id with value in Redis database"""
        # Check key existed
        len_token = await self._redis.exists(f"token:{key}")

        # Status
        if len_token == 0: raise TokenExpiredError()
        return True