"""
logger.py
Membuat logger yang menulis ke DUA tempat sekaligus:
  1. layar (terminal)              -> supaya kita bisa lihat prosesnya langsung
  2. file logs/etl_YYYYMMDD.log    -> bukti/audit trail setiap ETL berjalan
"""
import logging
from datetime import datetime

from config import LOG_DIR


def get_logger(name: str = "etl") -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:            # sudah dibuat sebelumnya -> pakai yang ada
        return logger

    logger.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
                            datefmt="%Y-%m-%d %H:%M:%S")

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    file_handler = logging.FileHandler(
        LOG_DIR / f"etl_{datetime.now():%Y%m%d}.log", encoding="utf-8")
    file_handler.setFormatter(fmt)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(fmt)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    return logger
