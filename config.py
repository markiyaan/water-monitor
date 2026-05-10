# =========================
# ⚙️ КОНФІГУРАЦІЯ БД
# =========================

import os

DB_CONFIG = {
    "host": os.environ.get("MYSQL_HOST", "viaduct.proxy.rlwy.net"),
    "user": os.environ.get("MYSQL_USER", "root"),
    "password": os.environ.get("MYSQL_PASSWORD", "cWErIXCPzgeTamnLRZTpCjNYcNrxxRdE"),
    "database": os.environ.get("MYSQL_DATABASE", "railway"),
    "port": int(os.environ.get("MYSQL_PORT", 32742)),
    "charset": "utf8mb4",
}

