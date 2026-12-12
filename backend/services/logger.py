import logging
from logging.handlers import RotatingFileHandler
from backend.paths import LOGS_DIR

def create_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    LOG_PATH = LOGS_DIR / f'{name}.log'

    if not logger.handlers:
        format = logging.Formatter('[%(asctime)s] %(levelname)s in %(module)s: %(message)s', datefmt='%d/%m/%Y %H:%M:%S')
        handler = RotatingFileHandler(LOG_PATH, maxBytes=100000, backupCount=3, encoding='utf-8')
        handler.setFormatter(format)
        logger.addHandler(handler)

        logger.propagate = False

    return logger

