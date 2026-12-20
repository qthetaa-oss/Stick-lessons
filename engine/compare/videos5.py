"""Autopilot 07.12.2026 – three new 3-person comparisons (one clear number per figure).
build: CFG=videos5.py ./build.sh <name> <seed>"""
import sys
from videos4 import *   # noqa  (row, short, M_, age, CAP, V, helpers)

V.clear()
r7 = 0.07 / 12

# 1 ---- same $10,000 year-end bonus, 30 years
M = 360
def lump(a): return [0.0] + [a * (1 + r7) ** (m - 1) for m in range(1, M + 1)]
b_all, b_half = lump(10000), lump(5000)
V["bonus"] = dict(M=M, years=30, scale_min=10000, counter=lambda m, t, M=M: year_counter(m, t, M=M), fade_in=False,
    keys=[(15, 24), (19, 60), (22, 60), (26, 180), (28, 180), (33.5, 360)],
    rows=[row("SPENDS ALL $10,000", [0.0] * (M + 1), "white", "VACATION + NEW PHONE", final="sad"),
          row("SPENDS HALF", b_half, "white", "INVESTS $5,000 · ~7%"),
          row("INVESTS ALL $10,000", b_all, "green", "INVESTS $10,000 · ~7%", accent=True, final="cheer")],
    captions=[CAP(0, 19.0, 180, "SAME $10,000 BONUS.", 52), CAP(0.6, 19.0, 240, "THREE DECISIONS.", 44),
              CAP(1.6, 19.0, 300, "30 YEARS LATER…", 36, GREY),
              CAP(19.2, 25.8, 180, f"YEAR 5: $0 VS. {short(b_all[60])}", 44),
              CAP(26.1, 33.8, 180, f"YEAR 15: {short(b_all[180])}", 48, GREEN),
              CAP(34.2, 99, 160, f"$0 VS. {short(b_half[-1])} VS. {short(b_all[-1])}", 42),
              CAP(36.8, 99, 218, "FROM ONE BONUS.", 44),
              CAP(39.8, 99, 285, "WHAT DO YOU DO WITH YOURS?", 40, GREEN, "k")],
    disclaimer=STD_DISC)

# 2 ---- 1 hour a day for 10 years: read / train / scroll
M = 120
hrs = [0.0] + [365 / 12 * m for m in range(1, M + 1)]
books = lambda m, v, c: (f"{v / 7:,.0f} BOOKS", GREEN)
works = lambda m, v, c: (f"{v:,.0f} HRS", GREEN)
days = lambda m, v, c: (f"{v / 24:,.0f} DAYS", RED)
V["one_hour"] = dict(M=M, years=10, scale_min=300, counter=lambda m, t, M=M: year_counter(m, t, M=M), fade_in=False,
    keys=[(15, 24), (19, 24), (24, 60), (33.5, 120)],
    rows=[row("READS 1 HOUR A DAY", hrs, "green", "~1 BOOK A WEEK", accent=True, num=books, final="cheer"),
          row("TRAINS 1 HOUR A DAY", hrs, "green", "TRAINING · EVERY DAY", num=works, final="cheer"),
          row("SCROLLS 1 HOUR A DAY", hrs, "red", "FULL DAYS ON THE FEED", num=days, final="sad")],
    captions=[CAP(0, 18.8, 180, "1 HOUR A DAY.", 60), CAP(0.6, 18.8, 245, "FOR 10 YEARS.", 50),
              CAP(1.6, 18.8, 305, "WHERE DOES YOURS GO?", 36, GREY),
              CAP(19.1, 23.8, 180, "YEAR 2: 104 BOOKS VS. 30 DAYS.", 40),
              CAP(24.1, 33.8, 180, "SAME 3,650 HOURS.", 50),
              CAP(34.2, 99, 160, "521 BOOKS. 3,650 WORKOUTS.", 40), CAP(36.8, 99, 218, "OR 152 DAYS OF SCROLLING.", 40, RED),
              CAP(39.8, 99, 285, "WHICH ONE ARE YOU?", 56, GREEN, "k")],
    disclaimer=["ILLUSTRATION: 365 HOURS A YEAR, ~7 HOURS PER BOOK.", ""])

# 3 ---- same 2027 goal: save $10,000
M = 12
MON = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
def cum(xs):
    out = [0.0]
    for x in xs: out.append(out[-1] + x)
    return out
quit_ = cum([800, 200] + [0] * 10)
left = cum([300, 0, 150, 0, 400, 0, 0, 250, 0, 100, 0, 0])
auto = cum([200 * 52 / 12] * 12)
V["resolution"] = dict(M=M, years=1, scale_min=2000, fade_in=False,
    counter=lambda m, t: f"2027 · {MON[min(11, int(m))]}",
    events=[(k, 2.6 + 0.9 * (k - 1), 0.55) for k in range(1, 3)],
    keys=[(4.5, 2), (9, 4), (14, 6), (19, 8), (24, 10), (30.5, 12)],
    rows=[row("QUITS IN FEBRUARY", quit_, "white", lambda m, v: ("MOTIVATED!", GREY) if m < 2 else ("\"NEXT YEAR.\"", RED), final="sad"),
          row("SAVES WHAT'S LEFT", left, "white", "WHEN MONEY IS LEFT OVER"),
          row("AUTOMATES $200 A WEEK", auto, "green", "AUTO-TRANSFER ON PAYDAY", accent=True, final="cheer")],
    final_t=31.0,
    captions=[CAP(0, 15.8, 180, "SAME 2027 GOAL:", 52), CAP(0.6, 15.8, 240, "SAVE $10,000.", 56, GREEN),
              CAP(1.6, 15.8, 305, "WHO ACTUALLY MAKES IT?", 36, GREY),
              CAP(16.1, 30.8, 180, "MOTIVATION FADES. SYSTEMS DON'T.", 38),
              CAP(31.2, 99, 160, f"{M_(quit_[-1])} VS. {M_(left[-1])}", 46), CAP(33.8, 99, 218, f"VS. {M_(auto[-1])}", 52, GREEN),
              CAP(36.8, 99, 285, "WHICH ONE WILL YOU BE?", 46, GREEN, "k")],
    disclaimer=["ILLUSTRATION ONLY.", "NOT FINANCIAL ADVICE."])

if __name__ == "__main__":
    name, mode = sys.argv[1], sys.argv[2]
    v = Video(V[name])
    if mode == "still":
        from PIL import Image
        ims = [v.render(float(t)) for t in sys.argv[3:]]
        s = Image.new("RGB", (1080 * len(ims), 1920))
        for i, im in enumerate(ims): s.paste(im, (i * 1080, 0))
        s.resize((360 * len(ims), 640)).save(f"chk_{name}.png")
    elif mode == "audio": v.audio(f"{name}.wav")
    elif mode == "nums":
        for r in V[name]["rows"]: print(r["name"], round(r["value"][-1]))
    else: sys.exit(v.encode(float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]))
