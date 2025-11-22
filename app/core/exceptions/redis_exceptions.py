from fastapi import HTTPException, status
class RedisConnectionError(HTTPException):
    def __init__(self):
        super().__init__(status_code = status.HTTP_503_SERVICE_UNAVAILABLE,
                         detail = "❌ Cannot connect to Redis")

class TokenLimitedError(HTTPException):
    def __init__(self,
                 key :str,
                 max_tokens :str):
        super().__init__(status_code = status.HTTP_429_TOO_MANY_REQUESTS,
                         detail = f"❌ Access key: {key} reaches limited token ({max_tokens})")

class TokenExpiredError(HTTPException):
    def __init__(self):
        super().__init__(status_code = status.HTTP_401_UNAUTHORIZED,
                         detail = "❌ Token ID not found or expired!")