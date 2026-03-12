import csv
import json
from typing import List

from mapper.language_mapper import LanguageMapper
from model.content_block import ContentBlock
from model.csv_data import CSVData
from model.locale_content import LocaleContent
from utils.config_manager import get_config
from utils.logger import Logger
from dataclasses import asdict

class EmailTemplateParser:
    def __init__(self, language_mapper: LanguageMapper, csv_file, filter_ids=None, filter_languages=None, delimiter=','):
        """
        Initialize the parser with a CSV file path and delimiter.
        """
        self.csv_file = csv_file
        self.delimiter = delimiter
        self.data_set = {}
        self.logger = Logger.get_logger(__name__)
        self.filter_ids = filter_ids or []
        self.filter_languages = filter_languages or []
        self.language_mapper = language_mapper

        self.logger.info(f"Initialized EmailTemplateParser with file: {csv_file}, delimiter: '{delimiter}', filter_ids: {filter_ids}, filter_languages: {filter_languages}")

    def parse(self):

        """
        Parse the CSV file and build structured email templates.
        filter_ids: list of IDs to include (None = all)
        filter_languages: list of Languages to include (None = all)
        """

        filter_ids = set(l.upper() for l in self.filter_ids if l)
        filter_languages = set(l.strip() for l in self.filter_languages if l)

        self.logger.info(f"2. Parsing CSV file: {self.csv_file} with filters IDs: {filter_ids} and Languages: {filter_languages}")
        mappings = get_config().csv_mapping
        locale_mapping = mappings.get("locales")
        master_template_mapping = mappings.get("master")
        if master_template_mapping is None or locale_mapping is None:
            raise ValueError("CSV mapping not found")
        try:
            """
            Reads a CSV file and returns a populated CSVData object.
            - Row 0: ignored
            - Row 1: ContentBlock IDs (block_id)
            - Row 2+: locale-specific content
            """
            with open(self.csv_file, newline="", encoding="utf-8") as f:
                reader = list(csv.reader(f, delimiter=self.delimiter))

            if len(reader) < 2:
                raise ValueError("CSV must have at least 2 rows (target block IDs + 1 locale row)")

            block_ids = reader[1]  # 2nd row = ContentBlock IDs
            locale_rows = reader[2:]  # from 3rd row onward

            for row_index, row in enumerate(locale_rows, start=3):
                if not row or not row[0].strip():
                    self.logger.warning(f"Skipping empty or invalid row at index {row_index}")
                    continue
                csv_data = CSVData()

                blocks: List[ContentBlock] = []

                locale_content = LocaleContent()
                # start from 1 because first column is locale
                for i in range(0, len(row)):
                    # get value in second row in the same column
                    heading_2 = block_ids[i].strip() if i < len(block_ids) else None
                    if not heading_2:  # skip empty block IDs
                        continue

                    content = row[i].strip() if i < len(row) else None

                    # if row_2 is in csv_keys, set attribute, otherwise it's a block id
                    if heading_2 in locale_mapping:
                        setattr(locale_content, locale_mapping[heading_2], content)
                    elif heading_2 in master_template_mapping :
                        setattr(csv_data, master_template_mapping[heading_2], content)
                    else:
                        block_info = heading_2.split('|')
                        if isinstance(block_info, list) and len(block_info) == 2:
                            block_id, block_ref = block_info[0].strip(), block_info[1].strip()
                        else:
                            block_id, block_ref = block_info[0].strip(), None  # fallback if not a list

                        blocks.append(ContentBlock(block_id=block_id, block_ref=block_ref, content=content))

                if filter_ids and csv_data.master_template not in filter_ids:
                    continue
                if not locale_content.locale_code:
                    continue
                if filter_languages and locale_content.locale_code not in filter_languages:
                    continue

                key = LanguageMapper.convert_to_locale_key(locale_content.locale_code)
                locale = self.language_mapper.get_locale(key)
                locale_content.locale = locale

                locale_content.blocks = blocks
                if csv_data.master_template not in self.data_set:
                    self.data_set[csv_data.master_template] = csv_data
                else:
                    csv_data = self.data_set[csv_data.master_template]

                csv_data.locales[key] = locale
                csv_data.locale_contents.append(locale_content)
        except Exception as e:
            self.logger.error(f"Error reading CSV file: {e}")

        # Return structured templates as a list
        return list(self.data_set.values())

    def to_json(self, output_file):
        """
        Save structured templates to a JSON file.
        """
        with open(output_file, 'w', encoding='utf-8') as f:
            json_str = json.dumps({tid: data.to_dict() for tid, data in self.data_set.items()}, ensure_ascii=False, indent=2)
            f.write(json_str)
        self.logger.info(f"Structured email templates saved to {output_file}")
