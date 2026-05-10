# =========================
# 🏠 МАРШРУТ — ГОЛОВНА
# =========================

from flask import Blueprint
from db import get_conn
from analysis import analyze, NORMS

home_bp = Blueprint("home", __name__)


@home_bp.route("/")
def home():

    conn = get_conn()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT COUNT(DISTINCT name) AS stations
        FROM water_data
        WHERE LOWER(name) LIKE '%дністер%'
           OR LOWER(name) LIKE '%західний буг%'
    """)
    stations = cursor.fetchone()["stations"]

    cursor.execute("""
        SELECT MAX(year) AS last_year
        FROM water_data
        WHERE LOWER(name) LIKE '%дністер%'
           OR LOWER(name) LIKE '%західний буг%'
    """)
    last_year = cursor.fetchone()["last_year"]

    cursor.execute("""
        SELECT AVG(azot) AS avg_azot, AVG(kisen) AS avg_kisen
        FROM water_data
        WHERE LOWER(name) LIKE '%дністер%'
    """)
    dnister = cursor.fetchone()

    cursor.execute("""
        SELECT AVG(azot) AS avg_azot, AVG(kisen) AS avg_kisen
        FROM water_data
        WHERE LOWER(name) LIKE '%західний буг%'
    """)
    buh = cursor.fetchone()

    conn.close()

    dnister_status = analyze(
        float(dnister["avg_azot"] or 0),
        float(dnister["avg_kisen"] or 0)
    )
    buh_status = analyze(
        float(buh["avg_azot"] or 0),
        float(buh["avg_kisen"] or 0)
    )

    return f"""
    <html>
    <head>
        <title>Моніторинг річок Західного регіону</title>
        <style>
            body {{ margin:0; font-family:Arial; background:#eef2f7; }}
            .header {{
                background:linear-gradient(135deg, #2d6cdf, #4facfe);
                color:white; padding:40px 20px; text-align:center;
            }}
            .container {{ padding:30px; max-width:1200px; margin:auto; }}
            .metrics {{
                display:flex; gap:20px; flex-wrap:wrap; margin-top:-50px;
            }}
            .metric {{
                flex:1; min-width:220px; background:white; padding:20px;
                border-radius:14px; box-shadow:0 8px 25px rgba(0,0,0,0.1);
                text-align:center;
            }}
            .metric h2 {{ margin:0; font-size:28px; }}
            .cards {{ display:flex; gap:20px; flex-wrap:wrap; margin-top:30px; }}
            .card {{
                flex:1; min-width:260px; background:white; padding:25px;
                border-radius:14px; box-shadow:0 8px 25px rgba(0,0,0,0.1);
                transition:0.3s;
            }}
            .card:hover {{ transform:translateY(-5px) scale(1.02); }}
            .btn {{
                display:inline-block; margin-top:10px; padding:10px 15px;
                background:#2d6cdf; color:white; text-decoration:none;
                border-radius:8px;
            }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>🌍 Інформаційна система моніторингу екологічного стану річок Західного регіону</h1>
            <p>Система моніторингу якості води</p>
        </div>

        <div class="container">

            <div class="metrics">
                <div class="metric">
                    <h2>{stations}</h2>
                    <p>Станцій моніторингу</p>
                </div>
                <div class="metric">
                    <h2>{last_year}</h2>
                    <p>Останній рік даних</p>
                </div>
                <div class="metric">
                    <h2>{dnister_status}</h2>
                    <p>Стан Дністра</p>
                </div>
                <div class="metric">
                    <h2>{buh_status}</h2>
                    <p>Стан Західного Бугу</p>
                </div>
            </div>

            <div class="cards">
                <div class="card">
                    <h3>🗺 Карта</h3>
                    <p>Інтерактивна GIS карта з точками та аналізом по роках</p>
                    <a href="/map" class="btn">Відкрити</a>
                </div>
                <div class="card">
                    <h3>📊 Аналітика</h3>
                    <p>Графіки, діаграми та динаміка показників</p>
                    <a href="/graph" class="btn">Відкрити</a>
                </div>
                <div class="card">
                    <h3>📩 Зворотній зв'язок</h3>
                    <p>Повідомлення про забруднення або проблеми</p>
                    <a href="/feedback" class="btn">Відкрити</a>
                </div>
            </div>

            <div style="margin-top:40px; background:white; padding:20px; border-radius:12px;">
                <p><b>📊 Основні нормативи якості поверхневих вод (ДСТУ / ЄС):</b></p>
                <table border="1" cellpadding="8"
                       style="border-collapse:collapse; width:100%; font-size:14px;">
                    <tr style="background:#f2f2f2;">
                        <th>Показник</th><th>Хімічний символ</th>
                        <th>Одиниця</th><th>Норма</th><th>Пояснення</th>
                    </tr>
                    <tr><td>Азот</td><td>N (NO₃⁻ / NO₂⁻)</td><td>mg/L</td>
                        <td>≤ 1 (добре), до 3 (допустимо)</td>
                        <td>Загальний вміст азотних сполук</td></tr>
                    <tr><td>Кисень</td><td>O₂</td><td>mg/L</td>
                        <td>≥ 6 (норма), 4–6 (стрес), &lt;4 (критично)</td>
                        <td>Розчинений кисень у воді</td></tr>
                    <tr><td>Сульфат</td><td>SO₄²⁻</td><td>mg/L</td>
                        <td>≤ 250</td><td>Мінералізація води</td></tr>
                    <tr><td>Хлорид</td><td>Cl⁻</td><td>mg/L</td>
                        <td>≤ 250</td><td>Солоність води</td></tr>
                    <tr><td>Амоній</td><td>NH₄⁺</td><td>mg/L</td>
                        <td>≤ 0.5</td><td>Органічне забруднення</td></tr>
                    <tr><td>Нітрат</td><td>NO₃⁻</td><td>mg/L</td>
                        <td>≤ 50</td><td>Добрива, агрозабруднення</td></tr>
                    <tr><td>Нітрит</td><td>NO₂⁻</td><td>mg/L</td>
                        <td>≤ 0.5</td><td>Токсична проміжна форма азоту</td></tr>
                    <tr><td>Фосфат</td><td>PO₄³⁻</td><td>mg/L</td>
                        <td>≤ 0.1–0.5</td><td>Евтрофікація водойм</td></tr>
                </table>

                <br>
                <p>
                    <b>📏 Нормативна інтерпретація:</b><br>
                    🟢 Низьке — N ≤ 1 mg/L, O₂ ≥ 6 mg/L<br>
                    🟡 Помірне — середні значення<br>
                    🔴 Високе — N &gt; 3 mg/L або O₂ &lt; 6 mg/L
                </p>
                <p>
                    <b>🌊 Поточний стан:</b><br>
                    Дністер: <b>{dnister_status}</b><br>
                    Західний Буг: <b>{buh_status}</b>
                </p>
                <p>
                    <b>📌 Висновок:</b><br>
                    Оцінка базується на гідрохімічних показниках у mg/L
                    та порівнянні з нормативними межами якості поверхневих вод.
                </p>
            </div>

        </div>
    </body>
    </html>
    """
