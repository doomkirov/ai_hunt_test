from pathlib import Path

from pydantic_settings import BaseSettings

BASE_DIR = Path(__file__).parent
ENV_PATH = BASE_DIR.parent / '.env'


class Settings(BaseSettings):
    """
    Класс для хранения всех секретов из файла .env или передаваемых через docker-параметры. Будет дополняться по мере
    разработки
    """

    DB_HOST: str
    DB_PORT: int
    DB_USER: str
    DB_PASS: str
    DB_NAME: str
    LOG_LEVEL: str
    SECRET_KEY: str
    ALGORITHM: str
    JWT_COOKIE_NAME: str

    @property
    def db_url(self) -> str:
        return f'postgresql+asyncpg://{self.DB_USER}:{self.DB_PASS}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}'

    class Config:
        env_file = ENV_PATH
        extra = 'allow'


settings = Settings()
