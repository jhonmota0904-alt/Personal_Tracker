import logging
from logging.handlers import RotatingFileHandler
from backend.paths import LOGS_DIR

def criar_logger(nome: str) -> logging.Logger:
    logger = logging.getLogger(nome)
    logger.setLevel(logging.INFO)

    LOG_PATH = LOGS_DIR / f'{nome}.log'

    if not logger.handlers:
        formato = logging.Formatter('[%(asctime)s] %(levelname)s em %(module)s: %(message)s', datefmt='%d/%m/%Y %H:%M:%S')
        handler = RotatingFileHandler(LOG_PATH, maxBytes=100000, backupCount=3, encoding='utf-8')
        handler.setFormatter(formato)
        logger.addHandler(handler)

        logger.propagate = False

    return logger

