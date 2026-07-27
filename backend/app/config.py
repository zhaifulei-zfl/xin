from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用配置"""

    APP_NAME: str = "洪水预报系统"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = True

    # 数据库
    DATABASE_URL: str = "sqlite+aiosqlite:///./flood_forecast.db"

    # 文件上传
    UPLOAD_DIR: str = "./uploads"
    MAX_UPLOAD_SIZE: int = 100 * 1024 * 1024  # 100MB

    # 预报
    DEFAULT_LEAD_TIME: int = 24  # 默认预见期 (小时)

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
