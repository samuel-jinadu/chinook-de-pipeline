import logging
from src.config import LOGFILE, LOGLEVEL


def setup_logging(LOGLEVEL: str = LOGLEVEL):
    """
    Configure the root logger with console and file handlers.
    Call this once at application startup.
    """
    # Prevent duplicate handlers if called twice (e.g., during hot reload)
    if logging.getLogger().hasHandlers():
        logging.getLogger().handlers.clear()

    logging.basicConfig(
        level=getattr(logging, LOGLEVEL),
        filename=LOGFILE,
        format="%(asctime)s - %(levelname)s - %(name)s - %(funcName)s() - %(message)s",
    )

    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, LOGLEVEL))
    console_handler.setFormatter(
        logging.Formatter(
            "%(asctime)s - %(levelname)s - %(name)s - %(funcName)s() - %(message)s"
        )
    )
    logging.getLogger().addHandler(console_handler)


def getLogger(name: str):
    return logging.getLogger(name)
