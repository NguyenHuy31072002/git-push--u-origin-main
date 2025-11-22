from app.db.redis import RedisClient
from app.core.config import *
from app.db.postgres import PostgresClient

def init_postgres():
    """Start Postgres Connection"""
    global postgres_client
    # Init connection
    postgres_client = PostgresClient(user = POSTGRES_USER,
                                     password = POSTGRES_PASSWORD,
                                     database = POSTGRES_DB,
                                     host = POSTGRES_HOST,
                                     port = POSTGRES_PORT)
    return postgres_client

def init_redis():
    global redis_client
    redis_client = RedisClient(host = REDIS_HOST,
                               port = REDIS_PORT,
                               db = REDIS_DB)
    return redis_client

def get_redis():
    return redis_client

def get_postgres_client() -> PostgresClient:
    return postgres_client