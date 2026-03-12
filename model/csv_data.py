from dataclasses import dataclass, field
from typing import List
from model.locale_content import LocaleContent


@dataclass
class CSVData:
    master_template: str = ""
    master_language: str = "EN"
    master_campaign_id: int = 0
    locales: dict = field(default_factory=dict)
    locale_contents: List[LocaleContent] = field(default_factory=list)