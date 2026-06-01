import logging
import logging.handlers
import os

def setup_logger(name: str) -> logging.Logger:
    """
    Configure and return a named logger with:
    - RotatingFileHandler → logs/trading_bot.log (5MB max, 3 backups)
    - StreamHandler → console (INFO and above)
    Format: %(asctime)s | %(levelname)-8s | %(name)-20s | %(message)s
    Date format: %Y-%m-%d %H:%M:%S
    """
    os.makedirs("logs", exist_ok=True)
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    logger.setLevel(logging.DEBUG)

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)-20s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    fh = logging.handlers.RotatingFileHandler(
        "logs/trading_bot.log", maxBytes=5*1024*1024, backupCount=3
    )
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(formatter)

    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    ch.setFormatter(formatter)

    logger.addHandler(fh)
    logger.addHandler(ch)
    return logger
