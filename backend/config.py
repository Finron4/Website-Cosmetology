from dataclasses import dataclass

@dataclass(frozen=True)
class Settings:
    MIN_LENGTH: int = 4
    MAX_LENGTH: int = 20
    MAX_PHONE_LENGTH: int = 12
    ALLOW_ORIGINS = "http://localhost:5500"

settings = Settings()
