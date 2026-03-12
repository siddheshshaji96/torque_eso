import json
import re
from typing import List

from model.locale import Locale
from utils.config_manager import get_config


class LanguageMapper:
    def __init__(self):
        self.js_file_path = get_config().locale_mapper
        self.language_codes = self._load_js_file()
        # Create reverse mapping for code -> language
        #self.language_to_code = {v: k for k, v in self.language_codes.items()}
    
    def _load_js_file(self):
        """Load a JS file containing a dictionary and convert it to Python dict"""
        with open(self.js_file_path, "r", encoding="utf-8") as f:
            js_content = f.read()
        
        # Remove 'const languageCodes =' and trailing ';'
        js_content = re.sub(r"const\s+\w+\s*=\s*", "", js_content)
        js_content = js_content.strip().rstrip(";")
        
        # Convert JS-style quotes to Python compatible JSON quotes
        js_content = js_content.replace("'", '"')
        
        # Load as Python dict
        return json.loads(js_content)
    
    # def get_code(self, language_name):
    #     """Get the short code for a full language name"""
    #     code = self.language_to_code.get(language_name)
    #     if code is not None:
    #         return code.upper()
    #     return None
    
    def get_language(self, code):
        """Get the full language name for a short code"""
        return self.language_codes.get(code.lower())

    def get_locale(self, key):
        jsn = self.language_codes.get(key)
        if jsn:
            return Locale(language_name=jsn.get("languageName"),
                          country_name=jsn.get("countryName"),
                          language_code=jsn.get("languageCode"),
                          locale_code=jsn.get("localeCode"))
        return None

    @staticmethod
    def convert_to_locale_key(locale_code):
        key = locale_code.replace("-", "_") if "-" in locale_code else locale_code
        return key


    @staticmethod
    def get_language_code(locale_code):
        lang = locale_code.strip().split('-')[0]
        if isinstance(lang, List):
            return lang[0]
        else:
            return lang

    @staticmethod
    def extract_language_country_code(text: str):
        # Pattern: Language (Country) Code
        pattern = r'^(.*?)\s+\((.*?)\)\s+(.*?)$'
        match = re.match(pattern, text.strip())

        if match:
            language = match.group(1)
            country = match.group(2)
            code = match.group(3)
            locale = Locale(language_name=language,
                          country_name=country,
                          locale_code=code)
            return locale
        else:
            return None
