import os
from pathlib import Path

from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

load_dotenv()


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    proj_root: Path = Path(__file__).resolve().parents[2]
    data_dir: Path = proj_root / "data"
    bronze_dir: Path = data_dir / "bronze"
    silver_dir: Path = data_dir / "silver"
    gold_dir: Path = data_dir / "gold"
    models_dir: Path = proj_root / "models"

    dataset_id: str | None = os.getenv("DATASET_ID")
    dictionary_id: str | None = os.getenv("DICTIONARY_ID")

    dataset_file: Path = bronze_dir / "pede_raw_data.xlsx"
    dictionary_file: Path = bronze_dir / "pede_dictionary.pdf"
    silver_file: Path = silver_dir / "pede_silver_unified.csv"

    gold_db_path: Path = gold_dir / "passos_magicos.db"
    model_path: Path = models_dir / "random_forest_v1.pkl"
    metrics_path: Path = models_dir / "metrics.json"

    random_state: int = 42
    test_size: float = 0.2

    api_base_url: str = os.getenv("API_BASE_URL", "http://localhost:8000")


settings = Settings()
