from hashlib import pbkdf2_hmac
import os
import hmac
from src.config import settings


class Password:

    @staticmethod
    def generate_salt() -> bytes:
        return os.urandom(settings.SALT_LENGTH)

    @staticmethod
    def hash_password(password) -> str: # str -> str:str
        salt = Password.generate_salt()
        password = password.encode('utf-8')
        hashed = pbkdf2_hmac(settings.HASH_ALGORITHM, password, salt, 600_000 )
        return f"{salt.hex()}{settings.HASH_SEPARATOR}{hashed.hex()}"

    @staticmethod
    def verify_password(password: str, hashed_password: str) -> bool:
        salt_hash, pass_hash = hashed_password.split(settings.HASH_SEPARATOR)
        salt = bytes.fromhex(salt_hash)
        password = password.encode('utf-8')
        password = pbkdf2_hmac(settings.HASH_ALGORITHM, password, salt, 600_000).hex()
        return hmac.compare_digest(password, pass_hash)