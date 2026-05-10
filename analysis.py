# =========================
# 📏 НОРМАТИВИ ГДК (ДСТУ / ЄС)
# =========================

NORMS = {
    "azot":   2.0,    # мг/л — загальний азот (максимум)
    "kisen":  6.0,    # мг/л — розчинений кисень (мінімум!)
    "sulfat": 250.0,
    "hlorid": 250.0,
    "amoniy": 0.5,
    "nitrat": 50.0,
    "nitrit": 0.5,
    "fosfat": 0.1,
}

INDICATORS = {
    "Азот":    "azot",
    "Кисень":  "kisen",
    "Сульфат": "sulfat",
    "Хлорид":  "hlorid",
    "Амоній":  "amoniy",
    "Нітрат":  "nitrat",
    "Нітрит":  "nitrit",
    "Фосфат":  "fosfat",
}

COLORS = {
    "Азот":    "#e74c3c",
    "Кисень":  "#3498db",
    "Сульфат": "#2ecc71",
    "Хлорид":  "#9b59b6",
    "Амоній":  "#f1c40f",
    "Нітрат":  "#e67e22",
    "Нітрит":  "#1abc9c",
    "Фосфат":  "#34495e",
}

FIELDS = {
    "Азот, N":        "azot",
    "Кисень, O₂":     "kisen",
    "Сульфат, SO₄²⁻": "sulfat",
    "Хлорид, Cl⁻":    "hlorid",
    "Амоній, NH₄⁺":   "amoniy",
    "Нітрат, NO₃⁻":   "nitrat",
    "Нітрит, NO₂⁻":   "nitrit",
    "Фосфат, PO₄³⁻":  "fosfat",
}

SHORT_LABELS = {
    "Азот, N":        "N",
    "Кисень, O₂":     "O₂",
    "Сульфат, SO₄²⁻": "SO₄",
    "Хлорид, Cl⁻":    "Cl",
    "Амоній, NH₄⁺":   "NH₄",
    "Нітрат, NO₃⁻":   "NO₃",
    "Нітрит, NO₂⁻":   "NO₂",
    "Фосфат, PO₄³⁻":  "PO₄",
}


# =========================
# 📊 АНАЛІЗ СТАНУ
# =========================

def analyze(azot, kisen):
    """
    Визначає екологічний стан за азотом і киснем.
    Якщо один із показників відсутній — аналізує за наявним.
    """
    if azot is not None and kisen is not None:
        if azot > 3 or kisen < 6:
            return "🔴 Високе"
        if azot <= 1 and kisen >= 6:
            return "🟢 Низьке"
        return "🟡 Помірне"

    if azot is not None:
        if azot <= 1:   return "🟢 Низьке"
        if azot <= 3:   return "🟡 Помірне"
        return "🔴 Високе"

    if kisen is not None:
        if kisen >= 6:  return "🟢 Низьке"
        if kisen >= 4:  return "🟡 Помірне"
        return "🔴 Високе"

    return "⚪ Нема даних"


def check_norm(value, key):
    """
    Перевіряє значення відносно норми ГДК.
    Кисень — мінімальний поріг, решта — максимальний.
    """
    if value is None:
        return "❔"

    norm = NORMS.get(key)
    if norm is None:
        return "—"

    if key == "kisen":
        return "🟢 норма" if value >= norm else "🔴 перевищення"

    return "🟢 норма" if value <= norm else "🔴 перевищення"


def status_color(status):
    """Повертає hex-колір для відповідного статусу."""
    if "🔴" in status:  return "#e74c3c"
    if "🟡" in status:  return "#f1c40f"
    if "🟢" in status:  return "#2ecc71"
    return "#95a5a6"
