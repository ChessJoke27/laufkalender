"""Gesamtbericht des Lauf-Adventskalenders als PDF.

Aufruf: python3 bericht.py export.json bericht.pdf [urkunde-0.png urkunde-1.png]
export.json kommt aus window.__laufExport() der App.
"""
import json, sys, io, datetime
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                Image, PageBreak, KeepTogether)

PINE = colors.HexColor("#0f3b2e"); GOLD = colors.HexColor("#c9a227")
COL = ["#d7263d", "#178a7e"]
WD = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]

def load(path):
    d = json.load(open(path, encoding="utf-8"))
    names, unit, total = d["setup"]["names"], d["setup"]["unit"], float(d["setup"]["total"])
    def val(p, n):
        e = (d["runs"][p] or {}).get(str(n)) or {}
        v = e.get("v") if isinstance(e, dict) else None
        return float(v) if v and float(v) > 0 else 0.0
    def secs(p, n):
        e = (d["runs"][p] or {}).get(str(n)) or {}
        s = e.get("s") if isinstance(e, dict) else None
        return float(s) if s and val(p, n) > 0 and 0 < float(s) < 86400 else 0.0
    def rest(p, n):
        e = (d["runs"][p] or {}).get(str(n)) or {}
        return isinstance(e, dict) and e.get("rest") is True and val(p, n) == 0
    return d, names, unit, total, val, rest, secs

def dur(sec):
    sec = int(round(sec)); h, m, s = sec // 3600, sec % 3600 // 60, sec % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"

def fmt(x):
    return f"{x:.1f}".rstrip("0").rstrip(".").replace(".", ",")

def chart(names, val, rest, total, unitl, secs):
    has_pace = any(secs(p, n) for p in (0, 1) for n in range(1, 25))
    if has_pace:
        fig, (a1, a2, a3) = plt.subplots(3, 1, figsize=(7.2, 9.0), dpi=170)
    else:
        fig, (a1, a2) = plt.subplots(2, 1, figsize=(7.2, 6.4), dpi=170)
    days = list(range(0, 25))
    for p in (0, 1):
        cum, s = [0], 0
        for n in range(1, 25):
            s += val(p, n); cum.append(s)
        a1.plot(days, cum, color=COL[p], lw=2.4, label=names[p])
    a1.plot([0, 24], [0, total], color="#c9a227", ls="--", lw=1.6, label="gleichmäßig zum Ziel")
    a1.set_title(f"Gesamtstrecke ({unitl})", loc="left", fontsize=11, color="#0f3b2e", fontweight="bold")
    a1.set_xlim(0, 24); a1.set_xticks([1, 6, 12, 18, 24]); a1.grid(alpha=.25); a1.legend(frameon=False, fontsize=8)
    w = .38
    for p in (0, 1):
        xs = [n + (p - .5) * w for n in range(1, 25)]
        a2.bar(xs, [val(p, n) for n in range(1, 25)], width=w, color=COL[p], label=names[p])
        for n in range(1, 25):
            if rest(p, n):
                a2.bar(n + (p - .5) * w, 0.25, width=w, color="white", edgecolor=COL[p], hatch="////", lw=.6)
    a2.set_title(f"Strecke pro Tag ({unitl}) – schraffiert = Rasttag", loc="left", fontsize=11, color="#0f3b2e", fontweight="bold")
    a2.set_xticks(range(1, 25)); a2.tick_params(labelsize=7); a2.grid(axis="y", alpha=.25); a2.legend(frameon=False, fontsize=8)
    axes = [a1, a2]
    if has_pace:
        for p in (0, 1):
            pts = [(n, secs(p, n) / val(p, n) / 60) for n in range(1, 25) if secs(p, n)]
            if pts:
                a3.plot([x for x, _ in pts], [y for _, y in pts], "o-", color=COL[p], lw=2, ms=5, label=names[p])
                t = sum(secs(p, n) for n in range(1, 25) if secs(p, n)); dd = sum(val(p, n) for n in range(1, 25) if secs(p, n))
                a3.axhline(t / dd / 60, color=COL[p], ls="--", lw=1, alpha=.7)
        a3.invert_yaxis()
        a3.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{int(v)}:{int(round((v % 1) * 60)):02d}"))
        a3.set_title("Pace pro Lauf (min/km, oben = schneller; gestrichelt = Durchschnitt)", loc="left", fontsize=11, color="#0f3b2e", fontweight="bold")
        a3.set_xlim(0.5, 24.5); a3.set_xticks(range(1, 25)); a3.tick_params(labelsize=7); a3.grid(alpha=.25); a3.legend(frameon=False, fontsize=8)
        axes.append(a3)
    for a in axes:
        for sp in ("top", "right"): a.spines[sp].set_visible(False)
    fig.tight_layout()
    buf = io.BytesIO(); fig.savefig(buf, format="png"); plt.close(fig); buf.seek(0)
    return buf

def main():
    src, out = sys.argv[1], sys.argv[2]
    certs = sys.argv[3:5]
    d, names, unit, total, val, rest, secs = load(src)
    unitl = "Min." if unit == "min" else "km"
    st = getSampleStyleSheet()
    H1 = ParagraphStyle("h1", parent=st["Title"], textColor=PINE, fontSize=24, leading=28, spaceAfter=4)
    H2 = ParagraphStyle("h2", parent=st["Heading2"], textColor=PINE, spaceBefore=10)
    B = ParagraphStyle("b", parent=st["BodyText"], fontSize=10.5, leading=14)
    S = ParagraphStyle("s", parent=B, textColor=colors.HexColor("#5b6f66"), fontSize=9)
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=18*mm, rightMargin=18*mm, topMargin=16*mm, bottomMargin=16*mm,
                            title="Lauf-Adventskalender 2026 – Gesamtbericht", author="Lauf-Adventskalender")
    el = [Paragraph("Lauf-Adventskalender 2026", H1),
          Paragraph(f"Gesamtbericht · {names[0]} und {names[1]} · 1.–24. Dezember 2026 · Ziel {fmt(total)} {unitl} pro Person", S),
          Spacer(1, 8)]
    stats = d.get("stats") or [{}, {}]
    tot = [sum(val(p, n) for n in range(1, 25)) for p in (0, 1)]
    rows = [["", names[0], names[1]],
            [f"Gesamt ({unitl})", fmt(tot[0]), fmt(tot[1])],
            ["Ziel erreicht", *["ja" if tot[p] >= total else f"{round(tot[p]/total*100)} %" for p in (0, 1)]],
            ["Lauftage", *[str(stats[p].get("daysRun", "")) for p in (0, 1)]],
            ["Rasttage", *[str(stats[p].get("restDays", "")) for p in (0, 1)]],
            [f"Längster Lauf ({unitl})", *[fmt(stats[p].get("bestRun", 0)) for p in (0, 1)]],
            ["Beste Serie (Tage am Stück)", *[str(stats[p].get("maxStreak", "")) for p in (0, 1)]],
            [f"Ø pro Lauf ({unitl})", *[fmt(tot[p] / stats[p]["daysRun"]) if stats[p].get("daysRun") else "0" for p in (0, 1)]],
            *([["Gesamtzeit", *[dur(stats[p]["time"]) if stats[p].get("time") else "–" for p in (0, 1)]],
               ["Ø Pace (min/km)", *[dur(stats[p]["avgPace"]) if stats[p].get("avgPace") else "–" for p in (0, 1)]],
               ["Schnellste Pace (min/km)", *[dur(stats[p]["bestPace"]) if stats[p].get("bestPace") else "–" for p in (0, 1)]]] if unit == "km" else []),
            ["Christbaumkugeln", *[f"{len(d['milestones'][p])}" for p in (0, 1)]],
            ["Sonder-Challenges", *[f"{len((d.get('quests') or [[], []])[p])} von 12" for p in (0, 1)]]]
    t = Table(rows, colWidths=[62*mm, 54*mm, 54*mm])
    t.setStyle(TableStyle([("FONT", (0, 0), (-1, 0), "Helvetica-Bold", 11),
                           ("TEXTCOLOR", (1, 0), (1, 0), colors.HexColor(COL[0])), ("TEXTCOLOR", (2, 0), (2, 0), colors.HexColor(COL[1])),
                           ("FONT", (0, 1), (0, -1), "Helvetica", 10), ("FONT", (1, 1), (-1, -1), "Helvetica-Bold", 10.5),
                           ("ALIGN", (1, 0), (-1, -1), "RIGHT"), ("LINEBELOW", (0, 0), (-1, 0), 1, PINE),
                           ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2f6f3")]),
                           ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    el += [t, Spacer(1, 6),
           Paragraph(f"Zusammen gelaufen: <b>{fmt(tot[0] + tot[1])} {unitl}</b>.", B)]
    el.append(Paragraph("Ehrentitel und Kugeln", H2))
    for p in (0, 1):
        aw = "; ".join(f"<b>{a[0]}</b> ({a[1]})" for a in d["awards"][p])
        ms = ", ".join(d["milestones"][p]) or "–"
        qs = ", ".join(f"{q['t']} ({q['day']}.12.)" for q in (d.get("quests") or [[], []])[p]) or "–"
        el.append(Paragraph(f"<font color='{COL[p]}'><b>{names[p]}</b></font>: {aw}<br/>Kugeln: {ms}<br/>Sonder-Challenges: {qs}", B))
        el.append(Spacer(1, 4))
    el += [KeepTogether([Paragraph("Verlauf", H2), Image(chart(names, val, rest, total, unitl, secs), width=172*mm, height=(215 if any(secs(p, n) for p in (0, 1) for n in range(1, 25)) else 153)*mm)]), PageBreak()]
    el.append(Paragraph("Alle Tage im Überblick", H2))
    rows = [["Tag", "Datum", names[0], names[1], "Zusammen"]]
    for n in range(1, 25):
        wd = WD[datetime.date(2026, 12, n).weekday()]
        cells = []
        for p in (0, 1):
            if val(p, n):
                c = fmt(val(p, n)) + f" {unitl}"
                if secs(p, n): c += f" · {dur(secs(p, n))} ({dur(secs(p, n) / val(p, n))}/km)"
                cells.append(c)
            else:
                cells.append("Rasttag" if rest(p, n) else "–")
        rows.append([str(n), f"{wd}, {n}.12.", *cells, fmt(val(0, n) + val(1, n)) if (val(0, n) + val(1, n)) else ""])
    rows.append(["", "Summe", f"{fmt(tot[0])} {unitl}", f"{fmt(tot[1])} {unitl}", fmt(tot[0] + tot[1])])
    t = Table(rows, colWidths=[10*mm, 24*mm, 58*mm, 58*mm, 24*mm], repeatRows=1)
    t.setStyle(TableStyle([("FONT", (0, 0), (-1, 0), "Helvetica-Bold", 10), ("FONT", (0, 1), (-1, -1), "Helvetica", 9.5),
                           ("FONT", (0, -1), (-1, -1), "Helvetica-Bold", 10), ("LINEABOVE", (0, -1), (-1, -1), 1, PINE),
                           ("LINEBELOW", (0, 0), (-1, 0), 1, PINE), ("ALIGN", (2, 0), (-1, -1), "RIGHT"),
                           ("ROWBACKGROUNDS", (0, 1), (-1, -2), [colors.white, colors.HexColor("#f2f6f3")]),
                           ("TOPPADDING", (0, 0), (-1, -1), 3.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5)]))
    el.append(t)
    el.append(Spacer(1, 8))
    el.append(Paragraph(f"Datenstand: {d.get('exportedAt', '')[:16].replace('T', ' ')} UTC", S))
    for i, c in enumerate(certs):
        el += [PageBreak(), Paragraph(f"Urkunde {names[i]}", H2), Image(c, width=150*mm, height=150*mm*1754/1240)]
    doc.build(el)

if __name__ == "__main__":
    main()
