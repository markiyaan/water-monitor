# =========================
# 🗺 МАРШРУТ — КАРТА
# =========================

import folium
from flask import Blueprint, request
from db import get_conn
from analysis import analyze, status_color, FIELDS, SHORT_LABELS

map_bp = Blueprint("map_view", __name__)


def _build_marker(pt):
    """Будує HTML для popup маркера з кнопками по роках."""
    buttons = ""
    tables  = ""

    for year in sorted(pt["years"].keys()):
        p      = pt["years"][year]
        status = analyze(p.get("azot"), p.get("kisen"))
        color  = status_color(status)
        tid    = f"tbl_{year}_{pt['lat']}_{pt['lon']}"

        # міні-бари
        bars = ""
        for label, key in FIELDS.items():
            v = p.get(key)
            if v is None:
                continue
            h = min(float(v) * 3, 60)
            bars += f"""
            <div style="flex:1; text-align:center;">
                <div style="background:{color}; height:{h}px; border-radius:4px;"></div>
                <div style="font-size:9px;">{SHORT_LABELS[label]}</div>
            </div>"""

        chart_html = f"""
        <div style="display:flex; gap:4px; align-items:flex-end;
                    height:70px; margin-bottom:6px;">
            {bars}
        </div>"""

        # рядки таблиці
        rows_html = ""
        for label, key in FIELDS.items():
            v = p.get(key)
            if v is not None:
                rows_html += f"<tr><td>{label}</td><td>{v}</td></tr>"

        if not rows_html:
            continue

        tables += f"""
        <div id="{tid}" style="display:none;">
            <div style="font-weight:bold; margin-bottom:6px;">
                {pt['name']} • {year}
            </div>
            {chart_html}
            <table style="width:100%; font-size:12px; border-collapse:collapse;">
                <tr><th style="text-align:left;">Показник</th><th>Значення</th></tr>
                {rows_html}
                <tr><td><b>Стан</b></td><td>{status}</td></tr>
            </table>
        </div>"""

        buttons += f"""
        <button style="margin:2px; padding:5px 9px; border:none; border-radius:6px;
                       background:{color}; color:white; font-size:12px; cursor:pointer;"
                onclick="
                    var blocks = this.parentElement.parentElement
                        .querySelectorAll('div[id^=tbl]');
                    blocks.forEach(b => b.style.display='none');
                    document.getElementById('{tid}').style.display='block';
                ">
            {year}
        </button>"""

    if not tables:
        return None

    return f"""
    <div style="width:320px; max-height:280px; display:flex; flex-direction:column;">
        <div style="margin-bottom:8px;">{buttons}</div>
        <div style="overflow-y:auto; max-height:200px;
                    border-top:1px solid #eee; padding-top:6px;">
            {tables}
        </div>
    </div>"""


@map_bp.route("/map")
def map_view():

    river       = request.args.get("river", "all").lower()
    year_filter = request.args.get("year",  "all")

    # --- запит до БД ---
    river_cond = {
        "dnister": "LOWER(name) LIKE '%дністер%'",
        "buh":     "LOWER(name) LIKE '%західний буг%'",
    }.get(river, "(LOWER(name) LIKE '%дністер%' OR LOWER(name) LIKE '%західний буг%')")

    conn = get_conn()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(f"SELECT * FROM water_data WHERE {river_cond}")
    rows = cursor.fetchall()
    conn.close()

    # --- групування по координатах ---
    points = {}
    for r in rows:
        if r["lat"] is None or r["lon"] is None:
            continue
        key = (round(r["lat"], 4), round(r["lon"], 4))
        if key not in points:
            points[key] = {"name": r["name"], "lat": r["lat"],
                           "lon": r["lon"], "years": {}}
        points[key]["years"][str(r["year"])] = r

    # --- фільтр по роках ---
    if year_filter != "all":
        points = {
            k: {**v, "years": {y: r for y, r in v["years"].items()
                               if y == year_filter}}
            for k, v in points.items()
            if year_filter in v["years"]
        }

    # --- карта ---
    m = folium.Map(location=[49, 24], zoom_start=7, tiles="CartoDB positron")

    for pt in points.values():
        popup_html = _build_marker(pt)
        if popup_html:
            folium.Marker(
                location=[pt["lat"], pt["lon"]],
                popup=folium.Popup(popup_html, max_width=350),
                tooltip=pt["name"]
            ).add_to(m)

    map_html = m._repr_html_()

    return f"""
    <html>
    <head>
        <title>GIS Карта</title>
        <style>
            html, body {{ margin:0; height:100%; font-family:Arial; background:#eef2f7; }}
            .wrapper {{
                display:flex; height:100vh; gap:12px;
                padding:12px; box-sizing:border-box;
            }}
            .map-box {{
                flex:3; background:white; border-radius:14px;
                overflow:hidden; box-shadow:0 6px 20px rgba(0,0,0,0.15);
            }}
            .map-box iframe {{ width:100% !important; height:100% !important; border:none; }}
            .side {{
                flex:1; background:white; border-radius:14px;
                padding:16px; box-shadow:0 6px 20px rgba(0,0,0,0.1); overflow:auto;
            }}
            .btn {{
                display:inline-block; margin:4px 4px 10px 0; padding:6px 10px;
                background:#2d6cdf; color:white; text-decoration:none;
                border-radius:8px; font-size:13px;
            }}
            .info {{
                margin-top:15px; padding:10px; border-radius:10px;
                background:#f7f9fc; border:1px solid #eee;
                font-size:12px; line-height:1.6;
            }}
        </style>
    </head>
    <body>
        <div class="wrapper">
            <div class="map-box">{map_html}</div>

            <div class="side">
                <a class="btn" href="/">← Меню</a>

                <h3>🌊 Річки</h3>
                <a class="btn" href="/map?river=all">Всі</a>
                <a class="btn" href="/map?river=dnister">Дністер</a>
                <a class="btn" href="/map?river=buh">Зх. Буг</a>

                <hr>

                <h3>📅 Рік</h3>
                <a class="btn" href="/map?river={river}&year=all">Всі</a>
                <a class="btn" href="/map?river={river}&year=2021">2021</a>
                <a class="btn" href="/map?river={river}&year=2022">2022</a>
                <a class="btn" href="/map?river={river}&year=2023">2023</a>
                <a class="btn" href="/map?river={river}&year=2024">2024</a>
                <a class="btn" href="/map?river={river}&year=2026">2026</a>

                <div class="info">
                    <b>Як визначається стан:</b><br><br>
                    <b>Азот + кисень:</b><br>
                    🔴 N &gt; 3 або O₂ &lt; 6<br>
                    🟢 N ≤ 1 і O₂ ≥ 6<br>
                    🟡 інші значення<br><br>
                    <b>Якщо є тільки один:</b><br>
                    • Азот: ≤1 норма / &gt;3 забруднення<br>
                    • Кисень: ≥6 норма / &lt;4 критично<br><br>
                    ⚪ Без N і O₂ — не оцінюється
                </div>
            </div>
        </div>
    </body>
    </html>
    """
