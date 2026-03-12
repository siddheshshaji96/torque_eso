from dataclasses import dataclass
from model.locale import Locale


@dataclass
class Campaign:
    id: int = None
    name: str = ''
    locale: Locale = None