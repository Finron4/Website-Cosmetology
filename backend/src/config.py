from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    MIN_LENGTH: int = 1
    MAX_LENGTH: int = 100
    MIN_PHONE_LENGTH: int = 10
    MAX_PHONE_LENGTH: int = 20
    ALLOW_ORIGINS = "http://localhost:5500"

settings = Settings()