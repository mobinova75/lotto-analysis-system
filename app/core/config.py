"""
애플리케이션 설정
"""
from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    """애플리케이션 설정"""

    # 서버 설정
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = True

    # API 설정
    LOTTO_API_URL: str = "https://www.dhlottery.co.kr/common.do"
    API_TIMEOUT: int = 10
    MAX_RETRIES: int = 3
    RATE_LIMIT_DELAY: float = 0.5

    # 파일 경로
    DATA_DIR: str = "./data"
    EXPORT_DIR: str = "./data/exports"

    @property
    def lotto_data_file(self) -> Path:
        """로또 데이터 파일 경로"""
        return Path(self.DATA_DIR) / "lotto_data.json"

    @property
    def statistics_file(self) -> Path:
        """통계 데이터 파일 경로"""
        return Path(self.DATA_DIR) / "statistics.json"

    @property
    def export_directory(self) -> Path:
        """내보내기 디렉토리 경로"""
        return Path(self.EXPORT_DIR)

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
