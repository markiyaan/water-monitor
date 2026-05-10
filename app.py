# =========================
# ▶️ ГОЛОВНИЙ ФАЙЛ ЗАПУСКУ
# =========================

from flask import Flask
from routes.home     import home_bp
from routes.feedback import feedback_bp
from routes.map_view import map_bp
from routes.graph    import graph_bp

app = Flask(__name__)
app.secret_key = "water_monitor_secret"

# Реєстрація маршрутів
app.register_blueprint(home_bp)
app.register_blueprint(feedback_bp)
app.register_blueprint(map_bp)
app.register_blueprint(graph_bp)


if __name__ == "__main__":
    import os
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5001)))
