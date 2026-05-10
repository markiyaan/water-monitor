# =========================
# 📊 МАРШРУТ — АНАЛІТИКА
# =========================

import plotly.graph_objs as go
from flask import Blueprint
from db import get_conn
from analysis import INDICATORS, COLORS

graph_bp = Blueprint("graph", __name__)


def _safe(v):
    """Замінює None / 0 на 0.01 для логарифмічної шкали."""
    return v if (v is not None and v > 0) else 0.01


def _build_line(rows, years):
    fig = go.Figure()
    for name, key in INDICATORS.items():
        fig.add_trace(go.Scatter(
            x=years,
            y=[_safe(r[key]) for r in rows],
            mode="lines+markers",
            name=name,
            line=dict(color=COLORS[name])
        ))
    fig.update_yaxes(
        type="log",
        tickmode="array",
        tickvals=[0.1, 10, 100],
        ticktext=["0.1", "10", "100"]
    )
    fig.update_layout(
        title="📈 Динаміка показників",
        xaxis_title="Рік",
        yaxis_title="Концентрація",
        template="plotly_white"
    )
    return fig.to_html(full_html=False)


def _build_bar(rows, years):
    fig = go.Figure()
    for name, key in INDICATORS.items():
        fig.add_trace(go.Bar(
            x=years,
            y=[_safe(r[key]) for r in rows],
            name=name,
            marker_color=COLORS[name]
        ))
    fig.update_layout(
        title="📊 Порівняння показників по роках",
        xaxis_title="Рік",
        yaxis_title="Значення",
        barmode="group",
        template="plotly_white"
    )
    return fig.to_html(full_html=False)


def _build_pie(rows):
    pie_data = []
    for r in rows:
        labels = [n for n, k in INDICATORS.items()
                  if r[k] is not None and r[k] > 0]
        values = [r[k] for n, k in INDICATORS.items()
                  if r[k] is not None and r[k] > 0]
        pie_data.append((labels, values, str(r["year"])))

    fig = go.Figure()
    if pie_data:
        labels, values, _ = pie_data[0]
        fig.add_trace(go.Pie(
            labels=labels,
            values=values,
            hole=0.3,
            marker=dict(colors=[COLORS[l] for l in labels])
        ))

    steps = [
        dict(
            method="update",
            args=[
                {"labels": [lbl], "values": [val],
                 "marker.colors": [[COLORS[l] for l in lbl]]},
                {"title": f"🥧 Структура ({yr})"}
            ],
            label=yr
        )
        for lbl, val, yr in pie_data
    ]

    fig.update_layout(
        title="🥧 Структура показників",
        sliders=[dict(active=0, currentvalue={"prefix": "Рік: "}, steps=steps)],
        template="plotly_white"
    )
    return fig.to_html(full_html=False)


def _build_table(rows):
    header = "<tr><th>Рік</th>" + \
             "".join(f"<th>{n}</th>" for n in INDICATORS) + "</tr>"
    body = ""
    for r in rows:
        body += f"<tr><td>{r['year']}</td>"
        for key in INDICATORS.values():
            v = r[key]
            body += f"<td>{round(v, 3) if v else '—'}</td>"
        body += "</tr>"
    return f"""
    <table border='1' cellpadding='5'
           style='border-collapse:collapse; width:100%; font-size:14px;'>
        <tr style='background:#f4f6f9;'>{header}</tr>
        {body}
    </table>"""


@graph_bp.route("/graph")
def graph():
    from flask import request

    river = request.args.get("river", "all").lower()

    river_cond = {
        "dnister": "LOWER(name) LIKE '%дністер%'",
        "buh":     "LOWER(name) LIKE '%західний буг%'",
    }.get(river, "(LOWER(name) LIKE '%дністер%' OR LOWER(name) LIKE '%західний буг%')")

    river_label = {
        "dnister": "р. Дністер",
        "buh":     "р. Західний Буг",
    }.get(river, "Всі річки")

    conn = get_conn()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(f"""
        SELECT year,
               AVG(azot)   AS azot,   AVG(kisen)  AS kisen,
               AVG(sulfat) AS sulfat, AVG(hlorid) AS hlorid,
               AVG(amoniy) AS amoniy, AVG(nitrat) AS nitrat,
               AVG(nitrit) AS nitrit, AVG(fosfat) AS fosfat
        FROM water_data
        WHERE {river_cond}
        GROUP BY year
        ORDER BY year
    """)
    rows = cursor.fetchall()
    conn.close()

    years = [str(r["year"]) for r in rows]

    line_html  = _build_line(rows, years)
    bar_html   = _build_bar(rows, years)
    pie_html   = _build_pie(rows)
    table_html = _build_table(rows)

    avg_azot = sum(r["azot"] or 0 for r in rows) / len(rows)
    if avg_azot > 2:
        conclusion = "🔴 Високий рівень забруднення азотом"
    elif avg_azot > 1:
        conclusion = "🟡 Середній рівень забруднення азотом"
    else:
        conclusion = "🟢 Низький рівень забруднення азотом"

    # Кнопки фільтру — підсвічуємо активну
    def btn(label, value):
        active = "background:#1a55c8;" if river == value else ""
        return f'<a href="/graph?river={value}" style="display:inline-block;margin:4px;padding:8px 16px;background:#2d6cdf;{active}color:white;text-decoration:none;border-radius:8px;font-size:14px;">{label}</a>'

    filter_html = f"""
    <div style="margin-bottom:20px;">
        <b style="margin-right:10px;">🌊 Річка:</b>
        {btn("Всі", "all")}
        {btn("Дністер", "dnister")}
        {btn("Західний Буг", "buh")}
    </div>"""

    return f"""
    <html>
    <head>
        <title>Аналітика</title>
        <style>
            body {{ margin:0; font-family:Arial; background:#eef2f7; }}
            .header {{
                background:linear-gradient(135deg, #2d6cdf, #4facfe);
                color:white; padding:30px; text-align:center;
            }}
            .container {{ max-width:1200px; margin:auto; padding:20px; }}
            .card {{
                background:white; border-radius:14px; padding:20px;
                margin-bottom:20px; box-shadow:0 8px 25px rgba(0,0,0,0.1);
            }}
            .card h2 {{ margin-top:0; }}
            .btn {{
                display:inline-block; margin-bottom:20px; padding:8px 14px;
                background:#2d6cdf; color:white; text-decoration:none;
                border-radius:8px;
            }}
            table {{ width:100%; border-collapse:collapse; font-size:14px; }}
            th, td {{ padding:8px; border:1px solid #ddd; text-align:center; }}
            th {{ background:#f4f6f9; }}
            .conclusion {{
                font-size:18px; font-weight:bold;
                text-align:center; padding:10px;
            }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>📊 Аналітика якості води</h1>
            <p>{river_label} · Динаміка показників по роках</p>
        </div>
        <div class="container">
            <a href="/" class="btn">← Назад</a>

            {filter_html}

            <div class="card">
                <h2>📈 Лінійний графік</h2>
                {line_html}
            </div>
            <div class="card">
                <h2>📊 Стовпчикова діаграма</h2>
                {bar_html}
            </div>
            <div class="card">
                <h2>🥧 Кругова діаграма</h2>
                {pie_html}
            </div>
            <div class="card">
                <h2>📋 Таблиця середніх значень</h2>
                {table_html}
            </div>
            <div class="card">
                <h2>🧠 Висновок</h2>
                <p class="conclusion">{conclusion}</p>
            </div>
        </div>
    </body>
    </html>
    """
