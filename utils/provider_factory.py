from utils.config_manager import get_config
from utils.playwright_provider import PlaywrightProvider
from utils.provider import Provider

class ProviderFactory:
    def __init__(self):
        # add more providers here
        self.providers = {
            "playwright": PlaywrightProvider()
        }


    def get_provider(self) -> Provider:
        config = get_config()
        provider = self.providers.get(config.provider)
        if provider is None:
            raise ValueError(f"Unknown provider: [{config.provider}]")

        return provider
