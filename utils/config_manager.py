import json
import os
from dataclasses import dataclass

import yaml
from typing import Optional, Dict
from pathlib import Path
from threading import Lock

from pydantic_settings import BaseSettings
from pydantic import Field, ValidationError

class Timeouts(BaseSettings):
    refresh_wait: int

# 1. Define the configuration schema
class Config(BaseSettings):
    login_url: str
    base_url: str
    campaign_page_url: str
    timeouts: Timeouts
    data_source: str
    locale_mapper: str
    retry_attempts: int
    headless: bool
    db_source: str
    default_language_profile: str
    debug: bool
    csv_delimiter: str
    csv_mapping_file: str
    csv_mapping: Dict = Field(default_factory=dict)
    provider: str
    overwrite_existing_translations: bool = False
    sso_enabled: bool

# 2. Singleton Configuration Manager
class ConfigManager:
    _instance = None
    _lock = Lock()

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, config_file: Optional[str] = None):
        if not hasattr(self, "_initialized"):
            self._initialized = True
            self.config = self._load_config(config_file)
            self.config.csv_mapping = self._load_csv_mapping()

    def _load_csv_mapping(self) -> Dict:
        with open(self.config.csv_mapping_file, "r") as f:
            return json.load(f)

    def _load_config(self, config_file: Optional[str]) -> Config:
        file_data = {}

        path = Path(config_file)
        if not path.exists():
            raise FileNotFoundError(f"Configuration file '{config_file}' not found.")

        with open(config_file, "r") as f:
            file_data = yaml.safe_load(f) or {}

        if not file_data:
            raise ValueError(f"Configuration file '{config_file}' is empty.")

        try:
            return Config(**file_data)
        except ValidationError as e:
            raise ValueError(f"Invalid configuration: {e}")

    def get(self) -> Config:
        return self.config


_config_manager = None

def get_config(config_file: Optional[str] = None) -> Config:
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigManager(config_file)
    return _config_manager.get()

@dataclass
class Credentials:
    """Stores login credentials."""
    sandbox: str
    username: str
    password: str

    @classmethod
    def from_env(cls) -> 'Credentials':
        """Creates Credentials instance from environment variables."""
        return cls(
            sandbox=os.getenv("SANDBOX"),
            username='dogan.denizci',#os.getenv("USERNAME"),
            password=os.getenv("PASSWORD")
        )
