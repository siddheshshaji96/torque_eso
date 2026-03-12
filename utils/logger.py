import logging
import os
import sys
import io

class Logger:
    _configured = False

    @classmethod
    def _configure(cls):
        if not cls._configured:
            os.makedirs("logs", exist_ok=True)

            # Force UTF-8 for console output
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

            logging.basicConfig(
                level=logging.INFO,
                format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
                handlers=[
                    logging.FileHandler("logs/automation.log", encoding="utf-8"),
                    logging.StreamHandler(sys.stdout)
                ]
            )
            cls._configured = True

    @classmethod
    def get_logger(cls, name: str) -> logging.Logger:
        cls._configure()
        return logging.getLogger(name)
