from dataclasses import dataclass

@dataclass
class Locale:
    language_name: str = ""
    country_name: str = ""
    language_code: str = ""
    locale_code: str = ""