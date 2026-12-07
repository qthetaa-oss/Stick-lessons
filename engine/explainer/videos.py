from kx import GREEN, RED, WHITE, GREY, GOLD
import math

G, R, Wt = GREEN, RED, WHITE
def P(text, **k): return ("pill", dict(text=text, **k))
def HD(*lines, **k): return ("head", dict(lines=list(lines), **k))
def B(num, unit=None, **k): return ("big", dict(num=num, unit=unit, **k))
def C(v0, v1, **k): return ("count", dict(v0=v0, v1=v1, **k))
def FIG(**k): return ("figure", k)
def IC(kind, **k): return ("icon", dict(kind=kind, **k))
def TX(s, **k): return ("text", dict(s=s, **k))

# ---- data ----
r = 0.07 / 12
def fv_month(pm, months): v = 0; out = [0]
v = 0
def series_month(pm, n):
    v = 0; out = [0.0]
    for m in range(n): v = (v + pm) * (1 + r); out.append(v)
    return out
S100 = series_month(1000, 331)          # 1000/month, ~27.5 years to 1M
def month_of(x): return next(i for i, v in enumerate(S100) if v >= x)
M100 = [month_of(k * 1e5) for k in range(1, 11)]
PAY = series_month(300, 360)
# christmas card balance
bal = [1000.0]; b = 1000.0
while b > 0: b = b * (1 + .22 / 12) - 35; bal.append(max(b, 0))

V = {}

V["black_friday"] = [
    dict(sub="It said 40% off. So you saved $200… right?", els=[P("BLACK FRIDAY", filled=True, col=R), B("-40%", None, col=R, y=620, size=230), HD(("YOU SAVED $200?", Wt), y=1050, size=70)]),
    dict(sub="No. You spent $300 on something you weren't planning to buy.", els=[P("WHAT REALLY HAPPENED"), B("$300", "SPENT", col=R), FIG(x=540, y=1450, s=0.7, pose="hold", at=0.3), IC("bag", cx=640, cy=1290, s=0.35, at=0.3)]),
    dict(sub="That's how sales work. The bigger the discount, the less you think.", els=[HD(("BIGGER DISCOUNT", Wt), ("=", GREY), ("LESS THINKING", R), y=640, size=84)]),
    dict(sub="The test: would you buy it at full price?", els=[P("THE TEST"), TX("Would you buy it at full price?", y=760, size=76)]),
    dict(sub="If not, it's not a deal. It's a discount on something you don't need.", els=[P("NOT A DEAL", col=R, strike_at=0.6), TX("A discount on something you don't need.", y=820, size=66, col=GREY)]),
    dict(sub="Invest that $300 instead. At ~7% a year, in 30 years it's about $2,300.", els=[P("$300 · INVESTED · 30 YEARS · ~7%"), C(300, 2284, col=G, at=0.3, unit="IN 30 YEARS"), ("curve", dict(vals=[300 * 1.07 ** k for k in range(31)], yb=1420, hgt=300, at=0.3))]),
    dict(sub="So the real price of that \"deal\" is $2,300.", els=[P("REAL PRICE OF THE DEAL"), B("$2,300", None, col=R)]),
    dict(sub="The best discount is the one you skip.", d=4.0, els=[HD(("THE BEST DISCOUNT", Wt), ("IS THE ONE", Wt), ("YOU SKIP.", G), y=700, size=86)]),
]

V["christmas_debt"] = [
    dict(sub="This Christmas could cost you until 2030.", els=[IC("gift", cy=760, s=1.0, col=R), HD(("PAID OFF IN 2030?", Wt), y=1100, size=80)]),
    dict(sub="Say you put $1,000 of gifts on a credit card. Interest: 22%.", els=[P("CREDIT CARD · 22% INTEREST"), IC("card", cy=800, s=1.1), B("$1,000", "OF GIFTS", y=1050, size=130)]),
    dict(sub="In January you pay $35 a month. Feels easy.", els=[P("MINIMUM PAYMENT"), B("$35", "PER MONTH"), FIG(x=540, y=1450, s=0.6, pose="happy", at=0.2)]),
    dict(sub="But most of that payment is interest. The balance barely moves.", els=[P("WHERE YOUR $35 GOES"), ("bars", dict(items=[("Interest", 18.3, R, "$18"), ("Debt", 16.7, G, "$17")], y0=640, maxv=35))]),
    dict(sub="It takes almost 3.5 years to pay it off.", els=[P("BALANCE"), ("curve", dict(vals=bal, col=R, yb=1300, hgt=560, labels=("JAN 2027", "2030")))]),
    dict(sub="You'll still be paying for this Christmas next Christmas. And the one after that. And the one after that.", els=[HD(("CHRISTMAS 2027", GREY), ("CHRISTMAS 2028", GREY), ("CHRISTMAS 2029", GREY), y=600, size=70, stagger=0.8, gap=1.6), FIG(x=540, y=1450, s=0.6, pose="sad", at=0.4)]),
    dict(sub="In the end you pay about $1,430 for a $1,000 Christmas.", els=[("receipt", dict(rows=[("Gifts", "$1,000", Wt), ("Interest", "+$430", R)], total=("You pay", "$1,430", R), y0=620))]),
    dict(sub="Set a budget before you shop. Pay in cash. Your future self will thank you.", d=5.0, els=[HD(("SET A BUDGET.", Wt), ("PAY IN CASH.", G), y=700, size=90, stagger=0.6)]),
]

V["no_buy"] = [
    dict(sub="Stop buying stuff for 30 days. Here's what the no-buy challenge does to your money.", els=[P("NO-BUY CHALLENGE", filled=True, col=G), HD(("STOP BUYING", Wt), ("FOR 30 DAYS.", Wt), y=620, size=110), TX("= $1,800 a year?", y=1020, size=90, col=G, at=0.5)]),
    dict(sub="For 30 days you only buy what you need. Rent, groceries, bills. Nothing else.", els=[P("30 DAYS"), HD(("RENT", Wt), ("GROCERIES", Wt), ("BILLS", Wt), y=620, size=80, stagger=0.4), TX("Nothing else.", y=1180, size=60, col=G, at=1.6)]),
    dict(sub="No takeout. No impulse buys. No \"I deserve this.\"", els=[P("TAKEOUT", y=640, strike_at=0.3, col=R), P("IMPULSE BUYS", y=780, strike_at=0.9, at=0.5, col=R), P("\"I DESERVE THIS\"", y=920, strike_at=1.5, at=1.0, col=R)]),
    dict(sub="If that saves just $15 a day, that's $450 in one month.", els=[P("$15 A DAY × 30"), C(0, 450, col=G, at=0.2)]),
    dict(sub="Do it once every 3 months: $1,800 a year.", els=[P("4 NO-BUY MONTHS A YEAR"), ("dots", dict(n=12, nfill=4, cols=6, y0=640, r=40, gapx=130)), B("$1,800", "PER YEAR", col=G, y=1000, size=140)]),
    dict(sub="Invest that every year for 20 years at ~7%: about $74,000.", els=[P("20 YEARS · ~7%"), C(0, 73792, col=G, at=0.2), ("curve", dict(vals=[1800 * ((1.07 ** k - 1) / .07) for k in range(21)], yb=1420, hgt=320, at=0.2))]),
    dict(sub="From saying no, four months a year.", els=[HD(("FROM SAYING", Wt), ("NO.", G), y=700, size=110)]),
    dict(sub="Try it in January. You'll find out what you really need.", d=4.5, els=[P("JANUARY", filled=True), TX("You'll find out what you really need.", y=800, size=70)]),
]

V["week_52"] = [
    dict(sub="Save $1 this week. End the year with $1,378. The 52-week challenge.", els=[P("52-WEEK CHALLENGE", filled=True, col=G), HD(("SAVE $1.", Wt), ("END WITH $1,378.", G), y=660, size=110)]),
    dict(sub="Week 1: save $1. Week 2: $2. Week 3: $3.", els=[HD(("WEEK 1 → $1", Wt), ("WEEK 2 → $2", Wt), ("WEEK 3 → $3", Wt), y=640, size=80, stagger=0.7)]),
    dict(sub="Every week, one dollar more. At first you won't even notice.", els=[("dots", dict(n=52, nfill=10, cols=8, y0=560, r=26, gapx=100))]),
    dict(sub="By week 52, you put away $52.", els=[P("WEEK 52"), B("$52", "THIS WEEK", col=G)]),
    dict(sub="At the end of the year you have $1,378.", els=[("dots", dict(n=52, nfill=52, cols=8, y0=520, r=26, gapx=100, dur=1.6)), B("$1,378", None, col=G, y=1250, size=130, at=1.6)]),
    dict(sub="Pro tip: do it backwards. Start with $52 in January when motivation is high…", els=[P("PRO TIP", filled=True, col=GOLD), HD(("JANUARY → $52", G), y=720, size=82)]),
    dict(sub="…and finish with $1 in December, when money is tight.", els=[P("PRO TIP", filled=True, col=GOLD), HD(("JANUARY → $52", GREY), ("DECEMBER → $1", G), y=720, size=82, stagger=0.0)]),
    dict(sub="Repeat it for 10 years, invest it, and it grows to about $19,000.", els=[P("10 YEARS · ~7%"), C(0, 19039, col=G)]),
    dict(sub="One dollar at a time.", d=3.5, els=[B("$1", None, col=G, y=700, size=220), TX("at a time.", y=1000, size=70)]),
]

V["pay_yourself"] = [
    dict(sub="Most people save what's left at the end of the month.", els=[P("MOST PEOPLE"), HD(("INCOME", Wt), ("− SPENDING", R), ("= SAVINGS?", GREY), y=640, size=84, stagger=0.5)]),
    dict(sub="The problem is, there's never anything left.", els=[B("$0", "LEFT OVER", col=R), FIG(x=540, y=1450, s=0.6, pose="sad", at=0.2)]),
    dict(sub="So flip it. Pay yourself first.", els=[HD(("PAY YOURSELF", Wt), ("FIRST.", G), y=720, size=110)]),
    dict(sub="On payday, 10% goes straight into savings. Automatically. Before anything else.", els=[P("PAYDAY"), HD(("INCOME", Wt), ("− 10% SAVINGS", G), ("= SPENDING", GREY), y=640, size=84, stagger=0.5)]),
    dict(sub="On a $3,000 paycheck, that's $300.", els=[P("$3,000 PAYCHECK"), ("bars", dict(items=[("You live on", 2700, (110, 110, 115), "$2,700"), ("You keep", 300, G, "$300")], y0=640, maxv=3000))]),
    dict(sub="You live on the rest. You get used to it in a few weeks.", els=[FIG(x=540, y=1350, s=0.9, pose="happy")]),
    dict(sub="But $300 a month, invested for 30 years at ~7%, becomes about $366,000.", els=[P("$300/MONTH · 30 YEARS · ~7%"), C(0, 365991, col=G, at=0.3, y=600, size=150, unit=None), ("curve", dict(vals=PAY, yb=1420, hgt=520, at=0.3))]),
    dict(sub="You're not saving what's left. You're spending what's left.", els=[HD(("DON'T SAVE", GREY), ("WHAT'S LEFT.", GREY), ("SPEND", Wt), ("WHAT'S LEFT.", G), y=560, size=84, stagger=0.4)]),
    dict(sub="That one change is the whole trick.", d=3.5, els=[TX("One change.", y=820, size=96, col=G)]),
]

R5 = ["Pay yourself first", "24-hour rule", "Emergency fund", "No card interest", "Invest boring"]
V["rules_2027"] = [
    dict(sub="5 money rules for 2027.", els=[B("2027", None, col=G, y=560, size=240), TX("5 money rules", y=900, size=80)]),
    dict(sub="1. Pay yourself first. Save on payday, not at the end of the month.", els=[("listing", dict(items=R5, active=0))]),
    dict(sub="2. The 24-hour rule. Want something over $50? Wait one day. Most of the time the want is gone.", els=[("listing", dict(items=R5, active=1))]),
    dict(sub="3. Build an emergency fund: 3 months of expenses. It turns a crisis into an inconvenience.", els=[("listing", dict(items=R5, active=2))]),
    dict(sub="4. Never pay credit card interest. If you can't pay it off this month, you can't afford it.", els=[("listing", dict(items=R5, active=3))]),
    dict(sub="5. Invest boring. Automatic, every month. Don't touch it.", els=[("listing", dict(items=R5, active=4))]),
    dict(sub="Five rules. One year. Save this and check back in December.", d=4.5, els=[HD(("SAVE THIS.", G), ("CHECK BACK IN", Wt), ("DECEMBER.", Wt), y=680, size=90)]),
]

yrs = [m / 12 for m in M100]
V["first_100k"] = [
    dict(sub="Charlie Munger said the first $100,000 is the hardest. Here's why he was right.", els=[B("$100K", None, col=G, y=620, size=220), TX("The hardest one.", y=950, size=70)]),
    dict(sub="Say you invest $1,000 a month at ~7% a year.", els=[P("$1,000/MONTH · ~7%"), FIG(x=540, y=1400, s=0.9, pose="stand")]),
    dict(sub="Your first $100,000 takes about 6.5 years.", els=[P("FIRST $100K"), B("6.5", "YEARS", col=Wt)]),
    dict(sub="The second $100,000? Only 4.5.", els=[P("SECOND $100K"), B("4.5", "YEARS", col=Wt)]),
    dict(sub="The third: about 3.5. The fourth: less than 3.", els=[("bars", dict(items=[("1st $100K", yrs[0], (120, 120, 125), "6.6 yrs"), ("2nd", yrs[1] - yrs[0], (120, 120, 125), "4.5 yrs"),
                                                                                        ("3rd", yrs[2] - yrs[1], G, "3.4 yrs"), ("4th", yrs[3] - yrs[2], G, "2.8 yrs")], y0=440, h=70, gap=40, maxv=yrs[0], stagger=0.4))]),
    dict(sub="Because now your money is working too.", els=[("curve", dict(vals=S100, yb=1350, hgt=700, labels=("YEAR 0", "YEAR 27"), marks=[(M100[0], "$100K"), (M100[4], "$500K")]))]),
    dict(sub="Near one million, the last $100,000 takes only about 15 months.", els=[P("LAST $100K"), B("15", "MONTHS", col=G)]),
    dict(sub="Same effort. Faster and faster.", els=[HD(("SAME EFFORT.", Wt), ("FASTER", G), ("AND FASTER.", G), y=680, size=96)]),
    dict(sub="If the start feels slow, that's normal. That's the hard part.", els=[FIG(x=540, y=1350, s=0.9, pose="walk")]),
    dict(sub="Don't quit at the hard part.", d=3.8, els=[HD(("DON'T QUIT", Wt), ("AT THE HARD PART.", G), y=760, size=88)]),
]

V["emergency_fund"] = [
    dict(sub="Your car breaks down. The repair: $1,200.", els=[IC("car", cy=820, s=1.1, col=R), B("$1,200", "REPAIR", y=1050, size=130)]),
    dict(sub="Without savings, it goes on a credit card. 22% interest. Months of stress.", els=[P("WITHOUT SAVINGS", col=R), IC("card", cy=780, s=0.9, col=R), FIG(x=540, y=1450, s=0.55, pose="sad", at=0.3)]),
    dict(sub="With an emergency fund, it's just a bad day. You pay it and move on.", els=[P("WITH AN EMERGENCY FUND", col=G), ("check", dict(cy=780)), FIG(x=540, y=1450, s=0.55, pose="stand", at=0.3)]),
    dict(sub="That's the difference between a crisis and an inconvenience.", els=[HD(("CRISIS", R), ("vs.", GREY), ("INCONVENIENCE", G), y=640, size=90)]),
    dict(sub="Start small: $20 a week. That's $1,040 in one year.", els=[P("$20 A WEEK"), C(0, 1040, col=G)]),
    dict(sub="Keep it in a separate account so you don't touch it.", els=[IC("lock", cy=860, s=1.1, col=G)]),
    dict(sub="Then slowly build it up to 3 months of expenses.", els=[P("GOAL"), ("dots", dict(n=3, nfill=3, cols=3, y0=860, r=70, gapx=200)), TX("3 months of expenses", y=1040, size=60)]),
    dict(sub="It's not exciting money. It's peace-of-mind money.", d=4.0, els=[HD(("PEACE-OF-MIND", G), ("MONEY.", Wt), y=760, size=96)]),
]

V["bnpl"] = [
    dict(sub="\"4 easy payments of $25.\" Sounds harmless, right?", els=[P("BUY NOW, PAY LATER"), HD(("4 × $25", Wt), y=740, size=150, font_fn=None)]),
    dict(sub="That's the point. Buy now, pay later doesn't feel like spending.", els=[TX("It doesn't feel like spending.", y=800, size=76, col=R)]),
    dict(sub="One plan is fine. But then the shoes. The headphones. The jacket. The gift.", els=[HD(("SHOES", Wt), ("HEADPHONES", Wt), ("JACKET", Wt), ("GIFT", Wt), ("…", GREY), y=520, size=78, stagger=0.45)]),
    dict(sub="Suddenly 5 small plans… and $125 is gone every month before you get paid.", els=[P("5 PLANS"), B("−$125", "EVERY MONTH", col=R)]),
    dict(sub="Miss one payment, and the fees start.", els=[P("LATE FEE", filled=True, col=R), FIG(x=540, y=1350, s=0.8, pose="sad")]),
    dict(sub="The problem isn't one purchase. It's that you stop seeing the total.", els=[("receipt", dict(rows=[("Shoes", "$25", Wt), ("Headphones", "$25", Wt), ("Jacket", "$25", Wt), ("Gift", "$25", Wt), ("Other", "$25", Wt)], total=("Every month", "$125", R), y0=470))]),
    dict(sub="Rule: if you can't pay for it today, you can't afford it today.", els=[P("THE RULE", filled=True, col=G), TX("Can't pay today? Can't afford today.", y=780, size=72)]),
    dict(sub="Pay later is still pay.", d=3.5, els=[HD(("PAY LATER", Wt), ("IS STILL PAY.", R), y=760, size=96)]),
]

V["rule_72"] = [
    dict(sub="How fast does your money double? Use the rule of 72.", els=[B("72", None, col=G, y=620, size=280), TX("The rule of 72", y=1000, size=70)]),
    dict(sub="Divide 72 by your interest rate. That's the years it takes to double.", els=[HD(("72 ÷ RATE", Wt), ("=", GREY), ("YEARS TO DOUBLE", G), y=640, size=90)]),
    dict(sub="Savings account at 2%? 36 years.", els=[P("SAVINGS ACCOUNT · 2%"), B("36", "YEARS", col=GREY)]),
    dict(sub="Stock market at ~7%? About 10 years.", els=[P("STOCK MARKET · ~7%"), B("10", "YEARS", col=G)]),
    dict(sub="$10,000 becomes $20,000, then $40,000, then $80,000… in 30 years.", els=[("bars", dict(items=[("Today", 10, (120, 120, 125), "$10K"), ("Year 10", 20, G, "$20K"), ("Year 20", 40, G, "$40K"), ("Year 30", 80, G, "$80K")], y0=440, h=70, gap=40, stagger=0.6))]),
    dict(sub="But it works the other way too.", els=[TX("It works the other way too.", y=820, size=76, col=R)]),
    dict(sub="Credit card debt at 22%? It doubles in about 3 years.", els=[P("CREDIT CARD DEBT · 22%"), B("3", "YEARS TO DOUBLE", col=R)]),
    dict(sub="72. One number. It tells you which side of compound interest you're on.", d=5.0, els=[B("72", None, col=G, y=560, size=220), TX("Which side are you on?", y=900, size=70)]),
]

V["cost_per_use"] = [
    dict(sub="Two pairs of boots. One costs $50. One costs $200.", els=[IC("boot", cx=310, cy=820, s=0.9), IC("boot", cx=770, cy=820, s=0.9, col=G, at=0.3), ("tag", dict(s="$50", x=300, y=1060, size=70)), ("tag", dict(s="$200", x=780, y=1060, size=70, col=G, at=0.3))]),
    dict(sub="The cheap one looks like the smart choice.", els=[IC("boot", cx=540, cy=820, s=1.1), ("check", dict(cx=780, cy=600, r=70, at=0.3))]),
    dict(sub="But it falls apart after 20 wears. That's $2.50 per wear.", els=[P("CHEAP · 20 WEARS"), B("$2.50", "PER WEAR", col=R)]),
    dict(sub="The good pair lasts years. 300 wears. That's 67 cents per wear.", els=[P("GOOD · 300 WEARS"), B("$0.67", "PER WEAR", col=G)]),
    dict(sub="The expensive boots are almost 4× cheaper.", els=[("bars", dict(items=[("$50 boots", 2.5, R, "$2.50 / wear"), ("$200 boots", 0.67, G, "$0.67")], y0=640, maxv=2.5))]),
    dict(sub="Don't ask \"what does it cost?\" Ask \"what does it cost per use?\"", els=[P("WHAT DOES IT COST?", y=640, strike_at=0.6), P("WHAT DOES IT COST PER USE?", y=800, filled=True, col=G, at=1.0, size=40)]),
    dict(sub="A gym membership you never use? The most expensive thing you own.", els=[P("GYM · $40/MONTH · 0 VISITS"), B("∞", "PER USE", col=R, size=220)]),
    dict(sub="Buy less. Buy better. Use it more.", d=4.0, els=[HD(("BUY LESS.", Wt), ("BUY BETTER.", Wt), ("USE IT MORE.", G), y=660, size=92, stagger=0.5)]),
]

V["price_in_hours"] = [
    dict(sub="Stop looking at prices in dollars. Look at them in hours.", els=[IC("clock", cy=820, s=1.1, col=G), TX("Prices in hours", y=1100, size=70)]),
    dict(sub="Say you make $20 an hour. After taxes, maybe $16.", els=[P("YOUR HOUR"), B("$16", "AFTER TAX")]),
    dict(sub="That $60 dinner? Almost 4 hours of work.", els=[P("$60 DINNER"), B("3.75", "HOURS OF WORK", col=GOLD)]),
    dict(sub="A $1,200 phone? 75 hours. Almost two full weeks of your life.", els=[P("$1,200 PHONE"), IC("phone", cy=640, s=0.6, at=0.0), B("75", "HOURS", col=R, y=900)]),
    dict(sub="A $500 car payment? Over 30 hours. Every single month.", els=[P("$500 CAR PAYMENT"), B("31", "HOURS · EVERY MONTH", col=R)]),
    dict(sub="Some things are still worth it. A lot of things aren't.", els=[P("WORTH IT", y=640, filled=True, col=G), P("NOT WORTH IT", y=800, col=R, at=0.6, strike_at=1.0)]),
    dict(sub="Money is just stored time.", els=[HD(("MONEY IS", Wt), ("STORED TIME.", G), y=740, size=100)]),
    dict(sub="Next time, ask: is this worth my hours?", d=4.0, els=[TX("Is this worth my hours?", y=800, size=84)]),
]

V["systems_goals"] = [
    dict(sub="Every January, millions set goals. By February, most have quit.", els=[P("JANUARY", y=600, filled=True), P("FEBRUARY", y=760, at=0.8, col=R, strike_at=1.3)]),
    dict(sub="The problem isn't the goal. A goal is just a wish with a date.", els=[HD(("GOAL", Wt), ("=", GREY), ("WISH + DATE", GREY), y=660, size=96)]),
    dict(sub="\"I want to save $10,000.\" That's a goal.", els=[P("GOAL", col=GREY), TX("\"I want to save $10,000.\"", y=800, size=70, col=GREY)]),
    dict(sub="\"Every payday, $200 moves automatically to savings.\" That's a system.", els=[P("SYSTEM", filled=True, col=G), TX("\"Every payday, $200 moves to savings. Automatically.\"", y=760, size=64)]),
    dict(sub="\"I want to get fit.\" That's a goal.", els=[P("GOAL", col=GREY), TX("\"I want to get fit.\"", y=800, size=70, col=GREY)]),
    dict(sub="\"I walk 20 minutes after dinner. Every day.\" That's a system.", els=[P("SYSTEM", filled=True, col=G), FIG(x=540, y=1300, s=0.9, pose="walk")]),
    dict(sub="Winners and losers often have the same goals. The difference is the system.", els=[FIG(x=330, y=1250, s=0.8, pose="arms_up", col=G), FIG(x=750, y=1250, s=0.8, pose="sad", col=GREY), ("tag", dict(s="SAME GOAL", x=540, y=560, size=56))]),
    dict(sub="This year, don't ask what you want. Ask what you'll do every day.", els=[P("WHAT DO I WANT?", y=640, strike_at=0.6), P("WHAT WILL I DO EVERY DAY?", y=800, filled=True, col=G, at=1.0, size=40)]),
    dict(sub="Forget the goal. Build the system.", d=4.0, els=[HD(("FORGET THE GOAL.", GREY), ("BUILD THE SYSTEM.", G), y=740, size=84, stagger=0.6)]),
]
