import argparse

from mapper.language_mapper import LanguageMapper
from services.email_template_parser import EmailTemplateParser
from utils.config_manager import get_config
from utils.logger import Logger
from utils.provider_factory import ProviderFactory

config = get_config("resources/config.yaml")

def run(provider_factory: ProviderFactory, file = None, ids: list = [], languages: list = []):
    logger = Logger.get_logger(__name__)
    if not file:
        logger.error("❌ No file provided. Exiting..")
        return

    logger.info(f"Filters - IDs: {ids}, Languages: {languages}")

    language_mapper = LanguageMapper()
    csv_parser = EmailTemplateParser(language_mapper, file, ids, languages, delimiter=config.csv_delimiter)
    data_source = csv_parser.parse()

    if not data_source:
        logger.error("❌ No campaigns found in the data source. Exiting.")
        return

    logger.info(f"✅ Loaded {len(data_source)} campaigns.")
    for campaign in data_source:
        locale_codes = [c.locale_code for c in campaign.locale_contents]
        logger.info(f"Campaign [{campaign.master_template}] locales queued: {locale_codes}")
    logger.info("🚀 Starting automation workflow...")

    provider = provider_factory.get_provider()
    provider.process(data_source)

if __name__ == "__main__":
    provider_fac = ProviderFactory()
    if config.debug:
        language_codes = ['de-DE', 'fr-FR', 'bg-BG', 'cs-CZ', 'da-DK', 'de-AT', 'de-CH', 'de-DE', 'en-GB', 'en-IE',
                          'en-US', 'es-ES', 'fi-FI', 'fr-BE', 'fr-CH', 'fr-FR', 'fr-LU', 'hu-HU', 'it-CH', 'it-IT',
                          'nl-BE', 'nl-NL', 'no-NO', 'pl-PL', 'pt-PT', 'ro-RO', 'sk-SK', 'sl-SI', 'sv-SE']
        run(provider_fac, config.data_source, ['3023'], ['en-US'])

    else:
        # Set up argument parser
        parser = argparse.ArgumentParser(description="Process a CSV file with an optional file path.")
        parser.add_argument("--csv_file", type=str, help="Pass csv file")
        parser.add_argument("--languages", action='append', help="Pass multiple languages")
        parser.add_argument("--ids", action='append', help="Pass multiple IDs")

        # Parse arguments
        args = parser.parse_args()
        run(provider_fac,args.csv_file, args.ids, args.languages)
