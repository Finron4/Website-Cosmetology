from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    DATABASE_URL: str
    MIN_LENGTH: int = 1
    MAX_LENGTH: int = 100
    MIN_PHONE_LENGTH: int = 10
    MAX_PHONE_LENGTH: int = 20
    ALLOW_ORIGINS: str = "http://localhost:5500"
    HASH_SEPARATOR: str = ":"
    HASH_ALGORITHM: str = "sha256"
    SALT_LENGTH: int = 16

# noinspection PyArgumentList
settings = Settings()