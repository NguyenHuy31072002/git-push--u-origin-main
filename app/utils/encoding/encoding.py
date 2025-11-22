# Import component
import hashlib, uuid, hmac
# Typing
from typing import Literal

class SHA256Encoding:
    @staticmethod
    def generate_sha256_temp_key(key: str,
                                 secret_token :str,
                                 type :Literal["short","full"] = "short",
                                 max_length :int = 32) -> str:
        # Define raw key
        raw = f"{key}:{uuid.uuid4()}:{secret_token}"
        # Encding
        sha256_token = hashlib.sha256(raw.encode()).hexdigest()
        return sha256_token[:max_length] if type == "short" else sha256_token

class HashingEncoding:
    @staticmethod
    def hash(value: str,
             secret_key: str) -> str:
        return hmac.new(secret_key.encode(), value.encode(), hashlib.sha256).hexdigest()