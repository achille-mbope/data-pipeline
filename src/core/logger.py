"""Zentraler Logger"""
import logging

def get_logger(name: str) -> logging.Logger:
    """Gibt einen Logger zurück, der mit dem angegebenen Namen konfiguriert ist.

    Args:
        name (str): Der Name des Loggers.

    Returns:
        logging.Logger: Der konfigurierte Logger.
    """
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.DEBUG)
    return logger