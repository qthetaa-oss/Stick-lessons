import sys
from videos import *
from engine import *
r7 = 0.07 / 12
def M_(v): return "${:,.0f}".format(v)
def short(v):
    return f"${v/1e6:.1f}M" if v >= 1e6 else (f"${v/1e3:,.0f}K" if v >= 1e4 else M_(v))
def row(name, vals, stack="white", sub="", accent=False, final=None, mode=None, num=None, cheer_at=None):
    d = dict(name=name, value=vals, stack=stack, accent=accent, final=final,
             mode=(lambda k: mode) if (mode is None or isinstance(mode, str)) else mode,
             num=num or (lambda m, v, c, s=stack: (money(v), GREEN if s == "green" else (RED if s == "red" else WHITE))),
             sub=(lambda m, v, s=sub: (s, GREY)) if isinstance(sub, str) else sub)
    if cheer_at: d["cheer_at"] = cheer_at
    return d
age = lambda a0, M: (lambda m, t: f"AGE {min(a0 + M // 12, a0 + int(m // 12))}")
D = ["ILLUSTRATION ONLY. SIMPLIFIED ASSUMPTIONS.", "NOT FINANCIAL ADVICE."]

# 1 college vs trade vs work
M = 264
def series(fn):
    out = [0.0]; tot = 0.0
    for m in range(1, M + 1): tot += fn(m); out.append(tot)
    return out
col = series(lambda m: -25000 / 12 if m <= 48 else 60000 * 1.03 ** ((m - 49) // 12) / 12)
tra = series(lambda m: 30000 / 12 if m <= 36 else 50000 * 1.03 ** ((m - 37) // 12) / 12)
wrk = series(lambda m: 30000 * 1.02 ** ((m - 1) // 12) / 12)
def netnum(arr):
    return lambda m, v, c, a=arr: (("-" + money(-interp(a, m))) if interp(a, m) < 0 else money(interp(a, m)), RED if interp(a, m) < 0 else WHITE)
cl = lambda a: [max(0, x) for x in a]
c30 = (col[144], tra[144], wrk[144]); c40 = (col[264], tra[264], wrk[264])
V["college"] = dict(M=M, years=22, scale_min=50000, counter=age(18, M),
    keys=[(15, 24), (18, 48), (21.5, 48), (24, 144), (27.5, 144), (33.5, 264)],
    rows=[row("GOES TO COLLEGE", cl(col), "white", lambda m, v: ("STUDENT DEBT", RED) if m < 48 else ("DEGREE · $60K START", GREY), num=netnum(col)),
          row("LEARNS A TRADE", cl(tra), "green", lambda m, v: ("APPRENTICE · PAID", GREY) if m < 36 else ("ELECTRICIAN · $50K", GREY), accent=True),
          row("STARTS WORKING", cl(wrk), "white", "NO DEGREE · $30K")],
    captions=[CAP(0.3, 19.0, 180, "THREE 18-YEAR-OLDS."), CAP(1.1, 19.0, 238, "COLLEGE. TRADE. OR WORK?", 40),
              CAP(2.4, 19.0, 300, "TOTAL EARNED MINUS TUITION.", 32, GREY),
              CAP(19.2, 23.8, 180, "AGE 22: $100K IN TUITION.", 40, RED),
              CAP(24.1, 33.8, 180, f"AGE 30: TRADE {short(c30[1])} · COLLEGE {short(c30[0])}", 32),
              CAP(34.2, 99, 160, f"AGE 40: COLLEGE {short(c40[0])}"), CAP(36.8, 99, 218, f"TRADE {short(c40[1])} · WORK {short(c40[2])}", 38),
              CAP(39.8, 99, 285, "WHICH PATH WOULD YOU PICK?", 42, GREEN, "k")],
    disclaimer=["ILLUSTRATION: PAY BEFORE TAX MINUS $25K/YR TUITION.", "NOT CAREER OR FINANCIAL ADVICE."])

# 2 penny vs million
M = 30
pen = [0.0] + [0.01 * 2 ** (d - 1) for d in range(1, M + 1)]
V["penny"] = dict(M=M, years=1, scale_min=1000, counter=lambda m, t: f"DAY {max(1, min(30, int(round(m))))}",
    events=[(d, 2.0 + 1.8 * d, 0.5) for d in range(1, 7)],
    keys=[(14, 6), (18, 10), (21, 20), (25, 25), (29, 28), (33.5, 30)],
    rows=[row("TAKES $1,000,000 NOW", [0.0] + [1e6] * M, "white", "CASH TODAY", final="sad"),
          row("TAKES 1 PENNY, DOUBLED DAILY", pen, "green", "DOUBLES EVERY DAY", accent=True, final="cheer")],
    floors=[930, 1430],
    captions=[CAP(0.3, 17.8, 180, "$1 MILLION RIGHT NOW."), CAP(1.1, 17.8, 238, "OR 1 PENNY, DOUBLED"), CAP(2.0, 17.8, 296, "EVERY DAY FOR 30 DAYS?", 42),
              CAP(18.1, 20.8, 180, "DAY 10: $5.12", 50, RED), CAP(21.1, 24.8, 180, "DAY 20: $5,242", 50),
              CAP(25.1, 33.8, 180, "THEN IT EXPLODES.", 56, GREEN),
              CAP(34.2, 99, 160, "DAY 30: $5,368,709."), CAP(36.8, 99, 218, "5X THE MILLION.", 44),
              CAP(39.8, 99, 285, "WHICH ONE DID YOU PICK?", 46, GREEN, "k")],
    disclaimer=["MATH EXAMPLE: $0.01 X 2^29 ON DAY 30.", "NOT FINANCIAL ADVICE."])

# 3 rent vs buy
M = 360
price, down, rate = 400000.0, 80000.0, 0.065 / 12
pay = (price - down) * rate / (1 - (1 + rate) ** -360)
buy = [0.0]; rent_nw = [0.0]; bal = price - down; inv = down
for m in range(1, M + 1):
    hv = price * 1.03 ** (m / 12)
    bal = bal * (1 + rate) - pay
    own_cost = pay + hv * 0.015 / 12
    rent = 2000 * 1.03 ** ((m - 1) // 12)
    inv = inv * (1 + r7) + max(0, own_cost - rent)
    buy.append(hv - max(bal, 0)); rent_nw.append(inv)
V["rent_buy"] = dict(M=M, years=30, scale_min=100000, counter=lambda m, t, M=M: year_counter(m, t, M=M),
    keys=[(15, 24), (19, 60), (22, 60), (26, 180), (28, 180), (33.5, 360)],
    rows=[row("BUYS A $400K HOUSE", buy, "white", f"20% DOWN · {M_(pay)}/MO + UPKEEP", accent=False),
          row("RENTS FOR $2,000", rent_nw, "green", "INVESTS DOWN PAYMENT + DIFFERENCE", accent=True)],
    floors=[930, 1430],
    captions=[CAP(0.3, 19.0, 180, "RENT OR BUY?"), CAP(1.1, 19.0, 238, "SAME BUDGET. 30 YEARS.", 42),
              CAP(2.4, 19.0, 300, "NET WORTH: HOME EQUITY VS. INVESTMENTS.", 30, GREY),
              CAP(19.2, 25.8, 180, f"YEAR 5: {short(buy[60])} VS. {short(rent_nw[60])}", 40),
              CAP(26.1, 33.8, 180, f"YEAR 15: {short(buy[180])} VS. {short(rent_nw[180])}", 40),
              CAP(34.2, 99, 160, f"YEAR 30: {short(buy[360])}"), CAP(36.8, 99, 218, f"VS. {short(rent_nw[360])}", 44),
              CAP(39.8, 99, 285, "TEAM RENT OR TEAM BUY? 👇".replace(" 👇", ""), 46, GREEN, "k")],
    disclaimer=["ILLUSTRATION: 6.5% MORTGAGE, 3% HOME & RENT GROWTH, 1.5% UPKEEP, ~7%.", "NOT FINANCIAL ADVICE."])

# 4 wedding
M = 360
def lump(a): return [0.0] + [a * (1 + r7) ** (m - 1) for m in range(1, M + 1)]
V["wedding"] = dict(M=M, years=30, scale_min=10000, counter=lambda m, t, M=M: year_counter(m, t, M=M),
    keys=[(15, 24), (19, 60), (22, 60), (33.5, 360)],
    rows=[row("$30K DREAM WEDDING", [0.0] * (M + 1), "white", "SPENT $30,000 ON ONE DAY", final="sad"),
          row("$15K WEDDING", lump(15000), "white", "INVESTS $15,000"),
          row("$5K WEDDING", lump(25000), "green", "INVESTS $25,000", accent=True, final="cheer")],
    captions=[CAP(0.3, 19.0, 180, "THREE COUPLES. $30,000 SAVED."), CAP(1.1, 19.0, 238, "HOW BIG SHOULD THE WEDDING BE?", 38),
              CAP(19.2, 25.0, 180, "ONE DAY VS. A HEAD START.", 44),
              CAP(25.3, 33.8, 180, "30 YEARS LATER…", 46),
              CAP(34.2, 99, 160, f"$0 VS. {short(lump(15000)[-1])}"), CAP(36.8, 99, 218, f"VS. {short(lump(25000)[-1])}"),
              CAP(39.8, 99, 285, "WAS THE PARTY WORTH IT?", 46, GREEN, "k")],
    disclaimer=STD_DISC)

# 5 employee vs self-employed vs side hustle
M = 120
def yearly(fn): return series_m(lambda m: fn((m - 1) // 12) / 12)
def series_m(fn):
    out = [0.0]; tot = 0.0
    for m in range(1, M + 1): tot += fn(m); out.append(tot)
    return out
SE = [15000, 32000, 18000, 60000, 85000, 100000, 115000, 130000, 145000, 160000]
emp = yearly(lambda y: 50000 * 1.03 ** y); sef = yearly(lambda y: SE[y]); sh = yearly(lambda y: 50000 * 1.03 ** y + min(24000, 4000 * y))
V["job_vs_boss"] = dict(M=M, years=10, scale_min=50000, counter=lambda m, t, M=M: year_counter(m, t, M=M),
    keys=[(15, 24), (18.5, 36), (22, 36), (26, 72), (28, 72), (33.5, 120)],
    rows=[row("9-TO-5 JOB", emp, "white", "$50K SALARY · +3%/YEAR"),
          row("QUITS TO BE HIS OWN BOSS", sef, "green", lambda m, v: ("BAD YEAR", RED) if 24 <= m < 36 else ("SELF-EMPLOYED", GREY), accent=True),
          row("9-TO-5 + SIDE HUSTLE", sh, "white", "JOB + GROWING SIDE BUSINESS")],
    captions=[CAP(0.3, 18.3, 180, "SAFE JOB OR OWN BUSINESS?"), CAP(1.1, 18.3, 238, "TOTAL EARNED OVER 10 YEARS.", 38, GREY),
              CAP(18.6, 25.8, 180, f"YEAR 3: {short(emp[36])} VS. {short(sef[36])}", 40),
              CAP(26.1, 33.8, 180, "THEN THE BUSINESS TAKES OFF.", 42, GREEN),
              CAP(34.2, 99, 160, f"JOB: {short(emp[-1])} · BOSS: {short(sef[-1])}", 40), CAP(36.8, 99, 218, f"JOB + SIDE HUSTLE: {short(sh[-1])}", 40),
              CAP(39.8, 99, 285, "WHICH ONE ARE YOU?", 56, GREEN, "k")],
    disclaimer=["ILLUSTRATION: GROSS INCOME, HYPOTHETICAL BUSINESS RESULTS.", "NOT FINANCIAL ADVICE."])

# 6 early bird vs night owl vs scroller (hours)
M = 120
hrs = [0.0] + [2 * 365 / 12 * m for m in range(1, M + 1)]
hnum = lambda col: (lambda m, v, c: (f"{v:,.0f} HRS", col))
V["early_night"] = dict(M=M, years=10, scale_min=500, counter=lambda m, t, M=M: year_counter(m, t, M=M),
    keys=[(15, 24), (19, 24), (24, 60), (33.5, 120)],
    rows=[row("EARLY BIRD · 5–7 AM", hrs, "green", "2 HOURS ON GOALS", accent=True, num=hnum(GREEN), final="cheer"),
          row("NIGHT OWL · 10 PM–12 AM", hrs, "green", "2 HOURS ON GOALS", num=hnum(GREEN), final="cheer"),
          row("SCROLLS IN BED", [0.0] * (M + 1), "white", "2 HOURS ON THE PHONE", num=hnum(WHITE), final="sad")],
    captions=[CAP(0.3, 18.8, 180, "EARLY BIRD OR NIGHT OWL?"), CAP(1.1, 18.8, 238, "WHO GETS MORE DONE?", 42),
              CAP(19.1, 23.8, 180, "YEAR 2: 1,460 HOURS EACH.", 44),
              CAP(24.1, 33.8, 180, "THE TIME OF DAY DOESN'T MATTER.", 38, GREY),
              CAP(34.2, 99, 160, "7,300 HOURS VS. 0."), CAP(36.8, 99, 218, "IT'S NOT WHEN. IT'S IF.", 44),
              CAP(39.8, 99, 285, "WHICH ONE ARE YOU?", 56, GREEN, "k")],
    disclaimer=["ILLUSTRATION: 2 HOURS A DAY FOR 10 YEARS.", ""])

# 7 lease vs loan vs cash
M = 120
lp = 40000 * (0.07 / 12) / (1 - (1 + 0.07 / 12) ** -60)
lease = [0.0] + [499.0 * m for m in range(1, M + 1)]
loan = [0.0] + [lp * min(m, 60) for m in range(1, M + 1)]
cash = [0.0] + [40000.0] * M
V["car_pay"] = dict(M=M, years=10, scale_min=10000, counter=lambda m, t, M=M: year_counter(m, t, M=M),
    keys=[(15, 24), (19, 60), (23, 60), (33.5, 120)],
    rows=[row("LEASES · $499/MONTH", lease, "red", "NEW CAR EVERY 3 YEARS", final="sad"),
          row("CAR LOAN · 7%", loan, "red", lambda m, v: (f"{M_(lp)}/MONTH", GREY) if m <= 60 else ("PAID OFF · KEEPS DRIVING", GREEN)),
          row("PAYS $40K CASH", cash, "red", "OWNS IT FROM DAY 1", accent=True, final="cheer")],
    captions=[CAP(0.3, 19.0, 180, "SAME $40,000 CAR."), CAP(1.1, 19.0, 238, "LEASE. LOAN. OR CASH?"),
              CAP(2.4, 19.0, 300, "TOTAL PAID OVER 10 YEARS.", 34, GREY),
              CAP(19.2, 22.8, 180, "YEAR 5: THE LOAN IS PAID OFF.", 40),
              CAP(23.1, 33.8, 180, "THE LEASE NEVER ENDS.", 46, RED),
              CAP(34.2, 99, 160, f"LEASE: {M_(lease[-1])} · NO CAR", 40), CAP(36.8, 99, 218, f"LOAN: {M_(loan[-1])} · CASH: $40,000", 38),
              CAP(39.8, 99, 285, "TEAM LEASE OR TEAM CASH?", 46, GREEN, "k")],
    disclaimer=["ILLUSTRATION: TOTAL PAYMENTS, EXCL. INSURANCE & FUEL.", "NOT FINANCIAL ADVICE."])

# 8 100k vs 50k
M = 240
s1 = fv_series(lambda m: 167, M); s2 = fv_series(lambda m: 625, M); s3 = fv_series(lambda m: 1667, M)
V["salary"] = dict(M=M, years=20, scale_min=6000, counter=lambda m, t, M=M: year_counter(m, t, M=M),
    keys=[(15, 24), (19, 60), (22, 60), (33.5, 240)],
    rows=[row("EARNS $100K · SAVES 2%", s1, "white", "NICE CAR. BIG APARTMENT.", final="sad"),
          row("EARNS $50K · SAVES 15%", s2, "white", "$625/MONTH  ·  ~7%"),
          row("EARNS $100K · SAVES 20%", s3, "green", "$1,667/MONTH  ·  ~7%", accent=True, final="cheer")],
    captions=[CAP(0.3, 19.0, 180, "IS $100K A YEAR RICH?"), CAP(1.1, 19.0, 238, "DEPENDS WHAT YOU KEEP.", 42),
              CAP(19.2, 25.0, 180, "INCOME IS NOT WEALTH.", 46, GREY),
              CAP(25.3, 33.8, 180, "20 YEARS LATER…", 46),
              CAP(34.2, 99, 160, f"$100K EARNER: {short(s1[-1])}", 42), CAP(36.8, 99, 218, f"$50K EARNER: {short(s2[-1])}", 42),
              CAP(39.8, 99, 285, "IT'S WHAT YOU KEEP.", 56, GREEN, "k")],
    disclaimer=STD_DISC)

if __name__ == "__main__":
    name, mode = sys.argv[1], sys.argv[2]
    v = Video(V[name])
    if mode == "still":
        from PIL import Image
        ims = [v.render(float(t)) for t in sys.argv[3:]]
        s = Image.new("RGB", (1080 * len(ims), 1920))
        for i, im in enumerate(ims): s.paste(im, (i * 1080, 0))
        s.resize((270 * len(ims), 480)).save(f"chk_{name}.png")
    elif mode == "audio": v.audio(f"{name}.wav")
    elif mode == "nums":
        for r in V[name]["rows"]: print(r["name"], round(r["value"][-1]))
    else: sys.exit(v.encode(float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]))
