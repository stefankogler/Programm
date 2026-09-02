"""Minimale SVG-Liniendiagramme ohne externe Abhängigkeiten (kein JS/CDN
nötig - das Programm läuft komplett offline)."""


def linien_chart(reihen: list, width=760, height=280, padding=40):
    """reihen: Liste von {"label": str, "farbe": str, "werte": [(x, y), ...]}.
    Gibt ein dict mit fertigen SVG-Polyline-"points"-Strings pro Reihe sowie
    Achsen-Beschriftungen zurück."""
    alle_x = [x for r in reihen for x, _ in r["werte"]]
    alle_y = [y for r in reihen for _, y in r["werte"]]
    if not alle_x or not alle_y:
        return None

    x_min, x_max = min(alle_x), max(alle_x)
    y_min, y_max = min(alle_y), max(alle_y)
    if y_min == y_max:
        y_min -= 1
        y_max += 1
    if x_min == x_max:
        x_max += 1

    def scale_x(x):
        return padding + (x - x_min) / (x_max - x_min) * (width - 2 * padding)

    def scale_y(y):
        return height - padding - (y - y_min) / (y_max - y_min) * (height - 2 * padding)

    linien = []
    for r in reihen:
        points = " ".join(f"{scale_x(x):.1f},{scale_y(y):.1f}" for x, y in r["werte"])
        linien.append({"label": r["label"], "farbe": r["farbe"], "points": points})

    y_ticks = []
    for i in range(5):
        y_val = y_min + (y_max - y_min) * i / 4
        y_ticks.append({"y": scale_y(y_val), "label": f"{y_val:,.0f}".replace(",", ".")})

    x_ticks = []
    schritt = max(1, round((x_max - x_min) / 6))
    x_val = x_min
    while x_val <= x_max:
        x_ticks.append({"x": scale_x(x_val), "label": str(int(x_val))})
        x_val += schritt

    return {
        "width": width, "height": height, "padding": padding,
        "linien": linien, "y_ticks": y_ticks, "x_ticks": x_ticks,
    }
