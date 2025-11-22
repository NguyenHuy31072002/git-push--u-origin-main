import uuid

from fastapi import APIRouter
# Redis
from app.startup import get_redis, get_postgres_client
# Encryption method
from app.utils.encoding import SHA256Encoding, HashingEncoding
# Config
from app.core.config import *
from app.core.config.constants import *
from loggers import SystemLogger
# Typing
from typing import Literal
from pytimeparse import parse
# Exception
from app.core.exceptions import *

# Define route
authentication_router = APIRouter()
ttl_periods = Literal["30m","1h"]

@authentication_router.post("/create_access_key")
async def create_access_key(citizen_id :str):
    # Get Postgres
    postgres_client = get_postgres_client()
    # Hashing citizen
    hashing_citizen = HashingEncoding.hash(value = citizen_id,
                                           secret_key = HASING_SECRET_KEY)

    # Check citizen card id first
    citizen_card_existance = await postgres_client.check_citizen_exist(hashed_citizen_id = hashing_citizen)
    # When card exist
    if citizen_card_existance:
        raise CitizenIDExistanceError()

    # Define access key
    access_key = f"atomi_{str(uuid.uuid4())[:20]}"
    # Create
    await postgres_client.register_user(citizen_id = hashing_citizen,
                                        access_key = access_key)
    return {"access_key": access_key,
            "status": "OK"}

@authentication_router.post("/get_access_token")
async def get_access_token(access_key :str,
                           ttl:ttl_periods):
    # Get redis
    redis_client = get_redis()
    postgres_client = get_postgres_client()

    # Check if access key existed in database
    access_key_existance = await postgres_client.check_access_key_exist(access_key = access_key)
    if not access_key_existance:
        # When access key not valid
        raise AccessKeyExistanceError()

    # Encoding with sha256 encoding type
    sha256_code = SHA256Encoding.generate_sha256_temp_key(key = access_key,
                                                          secret_token = SECRET_TOKEN)
    # Add brand key to code
    sha256_code = f"{BRAND_NAME}_{sha256_code}"

    # Parse ttl
    ttl = int(parse(ttl))

    try:
        # Get key
        await redis_client.insert_token_id(key = access_key,
                                           token = sha256_code,
                                           REDIS_EXPIRE_SECONDS = ttl)
        # Logging
        SystemLogger.info(f"New authentication key: {sha256_code}")
        # Return value
        return {"token_id": sha256_code}
    except TokenLimitedError as e:
        raise TokenLimitedError(key = access_key,
                                max_tokens = MAX_TOKENS)

