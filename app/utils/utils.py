# Redis
from app.startup import get_redis

async def cleanup_expired_tokens_for_user(user_id: str):
    """
    Cleaning up all expiration token of specific user id
    """
    # Get redis
    redis_client = get_redis()
    token_set_key = f"access:{user_id}"
    tokens = await redis_client.smembers(token_set_key)

    if not tokens:
        return

    # Check token existed in Token string
    pipe = redis_client.pipeline()
    for token in tokens:
        pipe.exists(f"token:{token.decode()}")
    exists_list = await pipe.execute()

    # Get expired token
    expired_tokens = [t for t, exists in zip(tokens, exists_list) if not exists]

    if expired_tokens:
        # *** Clean expires key
        await redis_client.srem(token_set_key, *expired_tokens)

async def cleanup_all_users():
    """
    Cleaning up all expiration token for all users existed in the system
    """
    # Get redis
    redis_client = get_redis()
    async for key in redis_client.scan_iter("access:*"):
        # Key ID
        key_id = bytes(key).decode().split(":")[-1]
        await cleanup_expired_tokens_for_user(key_id)

async def validate_token(token: str):
    """
    Validate incoming token id with token id in database
    """
    # Get redis
    redis_client = get_redis()
    await redis_client.validate_token_id(key = token)