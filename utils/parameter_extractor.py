from urllib.parse import urlparse, parse_qs

class ParameterExtractor:
    """Handles session extraction from URLs."""
    @staticmethod
    def extract_param(url: str, key: str) -> str:
        parsed_url = urlparse(url)
        query_params = parse_qs(parsed_url.query)
        return query_params.get(key, [None])[0]