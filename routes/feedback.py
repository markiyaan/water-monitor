# =========================
# 📩 МАРШРУТ — ЗВОРОТНІЙ ЗВ'ЯЗОК
# =========================

from flask import Blueprint, request
from db import get_conn

feedback_bp = Blueprint("feedback", __name__)


@feedback_bp.route("/feedback", methods=["GET", "POST"])
def feedback():

    if request.method == "POST":
        name    = request.form.get("name")
        phone   = request.form.get("phone")
        message = request.form.get("message")

        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO feedback (name, phone, message) VALUES (%s, %s, %s)",
            (name, phone, message)
        )
        conn.commit()
        conn.close()

        return """
        <html>
        <head><title>Успішно</title></head>
        <body style="margin:0; font-family:Arial; background:#f2f4f8;
                     display:flex; justify-content:center; align-items:center; height:100vh;">
            <div style="background:white; padding:40px; border-radius:12px;
                        box-shadow:0 5px 20px rgba(0,0,0,0.1); text-align:center; width:400px;">
                <h2 style="margin-bottom:10px;">Ваше повідомлення надіслане</h2>
                <p style="color:gray;">Дякуємо за вашу допомогу</p>
                <a href="/" style="display:inline-block; margin-top:20px; padding:10px 20px;
                                   background:#2d6cdf; color:white; text-decoration:none;
                                   border-radius:8px;">
                    Повернутися на головну
                </a>
            </div>
        </body>
        </html>
        """

    return """
    <html>
    <head><title>Зворотній зв'язок</title></head>
    <body style="margin:0; font-family:Arial; background:#eef2f7;
                 display:flex; justify-content:center; align-items:center; height:100vh;">
        <div style="background:white; padding:35px; border-radius:14px;
                    width:420px; box-shadow:0 8px 25px rgba(0,0,0,0.1);">
            <h2 style="text-align:center; margin-bottom:20px;">Зворотній зв'язок</h2>
            <form method="POST">
                <input name="name" placeholder="Ваше ім'я" required
                       style="width:100%; padding:12px; margin-bottom:12px;
                              border:1px solid #ddd; border-radius:8px;">
                <input name="phone" placeholder="Номер телефону"
                       style="width:100%; padding:12px; margin-bottom:12px;
                              border:1px solid #ddd; border-radius:8px;">
                <textarea name="message" placeholder="Ваше повідомлення"
                          style="width:100%; padding:12px; height:120px;
                                 border:1px solid #ddd; border-radius:8px; resize:none;">
                </textarea>
                <button type="submit"
                        style="width:100%; margin-top:15px; padding:12px;
                               background:#2d6cdf; color:white; border:none;
                               border-radius:8px; font-size:15px; cursor:pointer;">
                    Надіслати
                </button>
            </form>
            <p style="text-align:center; margin-top:15px;">
                <a href="/" style="color:#2d6cdf; text-decoration:none;">← Назад</a>
            </p>
        </div>
    </body>
    </html>
    """
