# =========================
# 🔌 ПІДКЛЮЧЕННЯ ДО БД
# =========================

import mysql.connector
from config import DB_CONFIG


def get_conn():
    """Повертає з'єднання з MySQL."""
    return mysql.connector.connect(**DB_CONFIG)
