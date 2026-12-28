"""Dynamic programming over states: what you hold, what you have visited, where you are in a tree or a number."""
from board import ask, board, graph, grid, intro
from dp_knapsack import upto
from dp_lines import plural
from engine import MERGE, case, explain, text


def money(x):
    return "-∞" if x <= -10 ** 8 else str(x)


def par(x):
    return f"({x})" if x < 0 else str(x)


# ═════════════════════════════════════════════════════════════════════════════
# Stock Trading with Cooldown
# ═════════════════════════════════════════════════════════════════════════════

ROWS = ["hold", "sold", "rest"]


def days(v, d, row, tones=None, bars=None, **extra):
    """The three rows, filled up to day d; on day d itself up to the given row."""
    n = len(v.prices)
    rows = [[money(x) if k < d or (k == d and r <= row) else None for k, x in enumerate(values)] for r, values in enumerate((v.hold, v.sold, v.rest))]
    return board(grid("prices", v.prices, "price per day", look="bars", tones=bars),
                 grid("state", rows, "most money at the end of the day, by situation", cols=[f"day {k}" if n < 7 else k for k in range(n)], heads=ROWS, tones=tones), **extra)


def day_step(row, build):
    def frame(e):
        v, d = e.a, e.a.d
        said, tones, links, line, question = build(v, d, v.prices[d])
        here = ("state", row, d)
        return (said, days(v, d, row, {(row, d): "now", **{(r, d - 1): t for r, t in tones}}, {d: "c"}, now=here,
                           links=[(("state", r, d - 1), here, t) for r, t in tones], formula=line), question)
    return frame


def hold_step(v, d, p):
    a, b, now = v.hold[d - 1], v.rest[d - 1] - p, v.hold[d]
    pick = f"Buying is better: {b}." if b > a else f"Keeping is better: {a}." if a > b else f"Both give {a}."
    return (f"HOLD: you own a share tonight. Either you had it yesterday ({a}), or you buy today: rested with {v.rest[d - 1]}, pay {p}. {pick}",
            [(0, "a"), (2, "b")], None, f"hold@now = max( {a}@a , {v.rest[d - 1]}@b - {p}@c ) = {now}@now",
            ask(f"Yesterday: hold {a}, rest {v.rest[d - 1]}. The price is {p}. What is hold today?", now,
                (b, "Keeping the share you have is worth more."), (a, "Buying today leaves you with more money."),
                (v.rest[d - 1] + p, "Buying costs money. Subtract the price.")))


def sold_step(v, d, p):
    a, now = v.hold[d - 1], v.sold[d]
    return (f"SOLD: you sell today. You must have held a share yesterday ({a}), and you get {p}: {now}. Tomorrow you may not buy.",
            [(0, "a")], None, f"sold@now = {par(a)}@a + {p}@c = {now}@now",
            ask(f"Yesterday hold was {a}. You sell at {p}. What is sold today?", now, (a - p, "Selling brings money in. Add the price."), (p, f"The share cost something first: hold is {a}.")))


def rest_step(v, d, p):
    a, b, now = v.rest[d - 1], v.sold[d - 1], v.rest[d]
    return (f"REST: no share, and free to buy tomorrow. Either you were resting ({a}), or you sold yesterday ({money(b)}) and the cooldown is over now. Best: {now}.",
            [(2, "a"), (1, "b")], None, f"rest@now = max( {a}@a , {money(b)}@b ) = {now}@now", None)


def cooldown_done(e):
    v, n = e.b, len(e.b.prices)
    end = 1 if v.sold[-1] > v.rest[-1] else 2
    tones, path, does, bars = {(end, n - 1): "good"}, [], [], {}
    r, d = end, n - 1
    while d > 0:
        if r == 0:
            back = 0 if v.hold[d] == v.hold[d - 1] else 2
            if back == 2:
                does.insert(0, f"buy on day {d} for {v.prices[d]}")
                bars[d] = "a"
        elif r == 1:
            back = 0
            does.insert(0, f"sell on day {d} for {v.prices[d]}")
            bars[d] = "good"
        else:
            back = 2 if v.rest[d] == v.rest[d - 1] else 1
        path.append((("state", r, d), ("state", back, d - 1), "good"))
        r, d = back, d - 1
        tones[(r, d)] = "good"
    if r == 0:
        does.insert(0, f"buy on day 0 for {v.prices[0]}")
        bars[0] = "a"
    out = [(f"At the end no share should be left over, so the answer is the better of sold ({money(v.sold[-1])}) and rest ({v.rest[-1]}): {e.result}.",
            days(v, n - 1, 2, {(end, n - 1): "good"}, answer=e.result))]
    if does:
        out.append(("Walk back through the table to see the trades.", days(v, n - 1, 2, tones, bars, links=path, answer=e.result, out=does)))
    return out


MACHINE = [(0.12, 0.25, "REST"), (0.88, 0.25, "HOLD"), (0.5, 0.95, "SOLD")]
MOVES = [(0, 1, "buy"), (1, 2, "sell"), (2, 0, "wait a day")]


def machine(tones=None, edges=None, **extra):
    return board(graph=graph(MACHINE, MOVES, tones, edges, height=120, directed="used"), **extra)


explain(
    "Stock Trading with Cooldown", "board", "best_profit",
    plain="You know the price of a share for every day. Buy and sell as often as you like, but own at most one share, and after selling you must wait one day before "
          "buying again. What is the largest profit?",
    slow="Every day you may buy, sell or wait, so the number of plans explodes: 3^n.",
    idea="At the end of a day you are in one of three situations: you HOLD a share, you SOLD one today, or you REST. For each day and each situation, remember only the "
         "most money you can have. The next day follows from these three numbers alone.",
    recipe=dict(box="hold, sold and rest: the most money at the end of day d in that situation.",
                choice="How did you get into this situation from yesterday's three?",
                start="Day 0: hold = -price (you bought), sold is impossible, rest = 0.",
                order="Day by day.",
                answer="The better of sold and rest on the last day."),
    rule="hold@now = max( hold@a , rest~-~price@b ) ; sold@now = hold~+~price@a ; rest@now = max( rest@a , sold@b )",
    time="O(n)", space="O(n)",
    smaller="Only yesterday's three numbers are read, so three variables are enough: O(1) memory.",
    why=intro("Three situations, and the moves between them.",
              ("REST: you own nothing and may buy. From here you can stay, or buy a share and get to HOLD.", machine({0: "now"}, {0: "good"})),
              ("HOLD: you own a share. You can keep it, or sell it and get to SOLD.", machine({1: "now"}, {1: "good"})),
              ("SOLD: you sold today. The rule says you may not buy tomorrow, so the only way leads back to REST.", machine({2: "now"}, {2: "good"}),
               ask("You sold today. What can you be tomorrow?", "only REST", ("HOLD or REST", "After selling you must wait one day. There is no arrow from SOLD to HOLD."))),
              ("Every trading plan is a walk through this triangle, one step per day. The cooldown rule is simply a missing arrow. The table finds the richest walk.",
               machine({0: "good", 1: "good", 2: "good"}, {0: "good", 1: "good", 2: "good"})),
              label="The machine"),
    notes={"cpp": "IMPOSSIBLE is far below any real amount, but not the smallest int: adding a price to it must not overflow.",
           "java": "IMPOSSIBLE is far below any real amount, but not Integer.MIN_VALUE: it must stay safe to calculate with.",
           "python": "float(\"-inf\") would work as well."},
    blocks={
        "first": text("The first day", "Either you buy at once, or you do nothing. Nothing can be sold yet.",
                      None, "Setting sold to 0 would pretend that a sale happened on day 0."),
        "day": text("Day by day", "Each day needs only the three numbers of the day before."),
        "hold": text("End the day with a share", "Keep yesterday's share, or buy today coming from REST.",
                     "Buying is only allowed from REST, not from SOLD. That one word is the whole cooldown rule.",
                     "Using max(rest, sold) - price ignores the cooldown."),
        "sold": text("Sell today", "You held a share yesterday and get today's price for it."),
        "rest": text("End the day free to buy", "You were resting already, or you sold yesterday and have now waited."),
        "done": text("The better ending", "Returns the better of sold and rest.", "Ending with an unsold share is never better than not having bought it."),
        "io": text("Read the input", "Reads the prices and prints the largest profit."),
    },
    frames={
        "first": lambda e: (f"Day 0. Buy now: you hold a share and are down {e.a.prices[0]}. Selling is impossible, nothing was bought: -∞. Or rest, with 0.",
                            days(e.a, 0, 2, {(r, 0): "base" for r in range(3)}, {0: "c"})),
        "day": lambda e: MERGE,
        "hold": day_step(0, hold_step),
        "sold": day_step(1, sold_step),
        "rest": day_step(2, rest_step),
        "done": cooldown_done,
    },
    cases=[
        case("Example", "Selling at 2 instead of 3 pays off, because the cooldown then ends before the price drops to 0.", [1, 2, 3, 0, 2]),
        case("Falling prices", "No trade pays off, so rest all the time.", [5, 3, 1]),
        case("One day", "Nothing can be bought and sold.", [4]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Stock Trading with K Transactions
# ═════════════════════════════════════════════════════════════════════════════

def trades(v, t, d, tones=None, bars=None, **extra):
    n = v.n
    rows = [[x if (r, c) <= (t, d) or c == 0 else None for c, x in enumerate(row)] for r, row in enumerate(v.profit)]
    return board(grid("prices", v.prices, "price per day", look="bars", tones=bars),
                 grid("profit", rows, "profit[t][d]: most profit up to day d with at most t trades", cols=range(n), heads=[plural(r, "trade") for r in range(v.k + 1)],
                      tones=tones), **extra)


def bought_on(v, t, d):
    """The day whose purchase the variable `bought` stands for, looking back from day d."""
    return max(range(d + 1), key=lambda k: (v.profit[t - 1][k] - v.prices[k], -k))


def trade_sell(e):
    v, t, d = e.a, e.a.t, e.a.d
    keep, sell, now = v.profit[t][d - 1], v.bought + v.prices[d], v.profit[t][d]
    b = bought_on(v, t, d - 1)
    said = (f"Day {d}, price {v.prices[d]}. Do nothing: {keep}, as yesterday. Or sell a share bought on day {b}: {v.bought} + {v.prices[d]} = {sell}. "
            + (f"Selling wins: {sell}." if sell > keep else f"Better to wait: {keep}."))
    return (said, trades(v, t, d, {(t, d): "now", (t, d - 1): "a", (t - 1, b): "b"}, {d: "now", b: "b"}, now=("profit", t, d), bought=v.bought,
                         links=[(("profit", t, d - 1), ("profit", t, d), "a"), (("profit", t - 1, b), ("profit", t, d), "b")],
                         formula=f"profit[{t}][{d}]@now = max( {keep}@a , {par(v.bought)}@b + {v.prices[d]} ) = {now}@now"),
            ask(f"Yesterday's profit is {keep}. A share in hand stands at {v.bought}, and today's price is {v.prices[d]}. What goes here?", now,
                (sell, "Nobody forces you to sell. Yesterday's profit stays available."), (keep, "Selling today gives more."),
                (keep + v.prices[d], "The share was not free. Its cost is inside the number for the share in hand.")))


def trade_buy(e):
    v, t, d = e.a, e.a.t, e.a.d
    if v.bought == e.b.bought:
        return MERGE if d < v.n - 1 else None
    if d == v.n - 1:
        return None
    before = v.profit[t - 1][d]
    return (f"Would today be a better day to buy? {plural(t - 1, 'trade')} so far earned {before}, minus the price {v.prices[d]} leaves {v.bought}. That beats {e.b.bought}, so remember it.",
            trades(v, t, d, {(t - 1, d): "b"}, {d: "b"}, bought=v.bought, formula=f"bought@now = {before}@b - {v.prices[d]} = {v.bought}@now"))


def trades_done(e):
    v = e.b
    t, d, does, bars = v.k, v.n - 1, [], {}
    while t and d:
        if v.profit[t][d] == v.profit[t][d - 1]:
            d -= 1
        elif v.profit[t][d] == v.profit[t - 1][d]:
            t -= 1
        else:
            b = next(b for b in range(d) if v.profit[t - 1][b] - v.prices[b] + v.prices[d] == v.profit[t][d])
            does.insert(0, f"buy {v.prices[b]}, sell {v.prices[d]}: +{v.prices[d] - v.prices[b]}")
            bars[b], bars[d] = "a", "good"
            t, d = t - 1, b
    corner = {(v.k, v.n - 1): "good"}
    out = [(f"The last corner uses all days and at most {plural(v.k, 'trade')}: {e.result}.", trades(v, v.k, v.n - 1, corner, answer=e.result))]
    if does:
        out.append(("The trades behind it: blue is where to buy, green is where to sell.", trades(v, v.k, v.n - 1, corner, bars, answer=e.result, out=does)))
    return out


explain(
    "Stock Trading with K Transactions", "board", "best_profit",
    plain="You know the price of a share for every day. You may buy and sell at most k times, and own at most one share at a time. What is the largest profit?",
    slow="Picking the k best single trades does not work, because they may overlap in time. Trying all combinations of days explodes.",
    idea="Allow one more trade at a time. With t trades, the last one was bought on some earlier day, with the money that t-1 trades had made by then. So keep one number "
         "while walking through the days: the best position with a share in hand.",
    recipe=dict(box="profit[t][d] is the most profit up to day d with at most t trades.",
                choice="Do nothing on day d, or sell the share of trade number t today.",
                start="0 trades or day 0: no profit.",
                order="Row by row (one more trade), each row day by day.",
                answer="profit[k][last day]."),
    rule="profit[t][d]@now = max( profit[t][d-1]@a , bought~+~price@b ) ; bought = best of profit[t-1][day]~-~price",
    time="O(k · n)", space="O(k · n)",
    smaller="Only the row above is read, so two rows are enough.",
    why=intro("Why one number is enough for the purchase.",
              ("You want to sell on day 4. On which earlier day should you have bought? Trying them all, for every day, takes n² steps per trade.",
               board(grid("prices", [3, 2, 6, 5, 7], "price per day", look="bars", tones={4: "now", 0: "b", 1: "b", 2: "b", 3: "b"}, cols=range(5)))),
              ("But the best day to have bought does not depend on when you sell. With no earlier profit it is simply the cheapest day so far: day 1.",
               board(grid("prices", [3, 2, 6, 5, 7], "price per day", look="bars", tones={4: "now", 1: "b"}, cols=range(5)), bought=-2),
               ask("Which day so far was the best one to buy?", "day 1", ("day 0", "3 is more expensive than 2."), ("day 3", "5 is much more expensive than 2."))),
              ("So carry one number along: how much money you have with a share in hand. Here -2. Selling at 7 makes it 5.",
               board(grid("prices", [3, 2, 6, 5, 7], "price per day", look="bars", tones={4: "good", 1: "b"}, cols=range(5)), bought=-2, profit=5)),
              ("With earlier trades their profit is added: money made so far, minus today's price. The larger that number, the better the day to buy.",
               board(grid("prices", [3, 2, 6, 5, 7], "price per day", look="bars", tones={1: "a", 2: "good", 3: "b", 4: "good"}, cols=range(5)), bought="4 - 5 = -1", profit="-1 + 7 = 6")),
              label="The key insight"),
    notes={"cpp": "bought starts with a purchase on day 0, so it is always a real position.",
           "java": "bought starts with a purchase on day 0, so it is always a real position.",
           "python": "100 trades and 1000 days make 100,000 boxes: no problem."},
    blocks={
        "table": text("No trades, no profit", "Row 0 and column 0 are 0."),
        "trade": text("Allow one more trade", "Moves to the next row and buys on day 0 as a first try."),
        "day": text("Day by day", "Goes through the days once per row."),
        "sell": text("Sell today, or do nothing", "The larger of yesterday's profit and selling the share in hand at today's price."),
        "buy": text("Is today a better day to buy?", "Money made with one trade less, minus today's price. Keep the best.",
                    "Using the row above guarantees that this purchase belongs to a new trade.",
                    "Reading profit[t] instead of profit[t-1] would allow more than k trades."),
        "done": text("Read the last corner", "Returns the best with all k trades allowed."),
        "io": text("Read the input", "Reads k and the prices."),
    },
    frames={
        "table": lambda e: ("On top the prices. Each row of the table allows one more trade. Without a trade, and on day 0, there is no profit.",
                            trades(e.a, 0, e.a.n - 1, {**{(0, d): "base" for d in range(e.a.n)}, **{(t, 0): "base" for t in range(e.a.k + 1)}})),
        "trade": lambda e: MERGE,
        "day": lambda e: MERGE,
        "sell": trade_sell,
        "buy": trade_buy,
        "done": trades_done,
    },
    cases=[
        case("Example", "Two trades catch both climbs.", 2, [3, 2, 6, 5, 0, 3]),
        case("Only one trade", "With one trade you must choose: the best single climb.", 1, [2, 5, 1, 7]),
        case("Falling prices", "The best is not to trade at all.", 2, [5, 3, 1]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Travelling Salesman
# ═════════════════════════════════════════════════════════════════════════════

CITY = "ABCDE"
SPOTS = {3: [(0.5, 0), (1, 1), (0, 1)], 4: [(0.1, 0), (0.9, 0), (0.9, 1), (0.1, 1)]}


def cities(seen):
    return "".join(CITY[c] for c in range(5) if seen >> c & 1)


def world(cost, tones=None, route=None, directed="used"):
    n = len(cost)
    pairs = [(a, b) for a in range(n) for b in range(a + 1, n)]
    edges, marks = [], {}
    for i, (a, b) in enumerate(pairs):
        way = (route or {}).get((a, b)), (route or {}).get((b, a))
        same = cost[a][b] == cost[b][a]
        # An arrow needs the direction it is used in, but the picture must not change: both are listed.
        edges += [(a, b, cost[a][b] if same else f"{cost[a][b]}/{cost[b][a]}"), (b, a, "")]
        marks[2 * i] = way[0] or ("out" if way[1] else None)
        marks[2 * i + 1] = way[1] or "hide"
    return graph([(x, y, CITY[i]) for i, (x, y) in enumerate(SPOTS[n])], edges, tones, marks, height=130, directed=directed)


def tour(v, tones=None, places=None, route=None, **extra):
    n = v.n
    rows = [[None if v.best[seen][c] == v.NONE else v.best[seen][c] for c in range(n)] for seen in range(1, v.everyone + 1, 2)]
    return board(grid("best", rows, "best[visited][last]: cheapest way from A", cols=CITY[:n], heads=[cities(s) for s in range(1, v.everyone + 1, 2)],
                      tones={((s - 1) // 2, c): t for (s, c), t in (tones or {}).items()}), graph=world(v.cost, places, route), **extra)


def tour_go(e):
    v = e.a
    if not hasattr(v, "more") or v.seen >> v.next & 1 or getattr(e.b, "next", None) == v.next and getattr(e.b, "more", None) == v.more and e.b.seen == v.seen \
            and e.b.last == v.last:
        return MERGE
    s, a, b = v.seen, v.last, v.next
    base, price, before, now = v.best[s][a], v.cost[a][b], e.b.best[v.more][b], v.best[v.more][b]
    said = f"Visited {cities(s)}, standing in {CITY[a]}, paid {base}. Go on to {CITY[b]} for {price}: {v.total}."
    if before == v.NONE:
        said += f" That is the first way to have visited {cities(v.more)} and stand in {CITY[b]}."
    elif now < before:
        said += f" Cheaper than the {before} known for {cities(v.more)} ending in {CITY[b]}, so replace it."
    else:
        said += f" But {cities(v.more)} ending in {CITY[b]} is known for {before}. Forget this one."
    cell = lambda q, c: ("best", (q - 1) // 2, c)  # noqa: E731
    places = {**{c: "a" for c in range(v.n) if s >> c & 1}, a: "b", b: "now"}
    question = None if before == v.NONE else ask(
        f"{cities(v.more)} ending in {CITY[b]} is known for {before}. This way costs {base} + {price} = {v.total}. What stays in the box?", now,
        (max(before, v.total), "Both ways visited the same cities and end in the same place. Keep only the cheaper one."),
        why="Same cities visited, same place now: the rest of the journey is the same, so only the cheaper way can win.")
    return (said, tour(v, {(s, a): "b", (v.more, b): "now"}, places, {(a, b): "now"}, links=[(cell(s, a), cell(v.more, b), "b")], now=cell(v.more, b),
                       formula=f"{base}@b + {price} = {v.total} ; box@now = {now}@now"), question)


def tour_home(e):
    v, n, full = e.b, e.b.n, e.b.everyone
    if not e.returned:
        return MERGE
    ends = {(full, c): "a" for c in range(1, n)}
    sums = ", ".join(f"{CITY[c]}: {v.best[full][c]} + {v.cost[c][0]} = {v.best[full][c] + v.cost[c][0]}" for c in range(1, n))
    out = [(f"All cities visited. Now add the way home to A from each possible last city. {sums}. The cheapest is {e.result}.",
            tour(v, ends, {c: "a" for c in range(n)}, answer=e.result),
            ask("All cities are visited. What is still missing in the cost?", "the way home to A", ("nothing", "The tour has to return to the first city.")))]
    last = min(range(1, n), key=lambda c: v.best[full][c] + v.cost[c][0])
    seen, order, marks, links = full, [last], {(full, last): "good"}, []
    while last:
        before = seen & ~(1 << last)
        came = next(c for c in range(n) if v.best[before][c] + v.cost[c][last] == v.best[seen][last])
        links.append((("best", (seen - 1) // 2, last), ("best", (before - 1) // 2, came), "good"))
        seen, last = before, came
        marks[(seen, last)] = "good"
        order.insert(0, last)
    steps = list(zip(order, order[1:] + [0]))
    out.append((f"Walking back through the table gives the tour {' → '.join(CITY[c] for c in order + [0])}: {' + '.join(str(v.cost[a][b]) for a, b in steps)} = {e.result}.",
                tour(v, marks, {c: "good" for c in range(n)}, {s: "good" for s in steps}, links=links, answer=e.result)))
    return out


FIVE = [(0, 0.5, "A"), (0.35, 0, "B"), (0.35, 1, "C"), (0.7, 0.5, "D"), (1, 0.5, "E")]
WAYS = [(0, 1, "4"), (1, 2, "3"), (2, 3, "2"), (0, 2, "6"), (2, 1, ""), (1, 3, "7"), (3, 4, "")]


def five(tones=None, edges=None, **extra):
    return board(graph=graph(FIVE, WAYS, tones, {4: "hide", **(edges or {})}, height=140, directed="used"), **extra)


explain(
    "Travelling Salesman", "board", "shortest_tour",
    plain="Start in one city, visit every other city exactly once, and come back. Which round trip is the cheapest?",
    slow="With 15 cities there are 14! orders: about 87 billion. Always going to the nearest city next is quick, but often wrong.",
    idea="Two partial trips that visited the same cities and stand in the same city now have exactly the same options left. The order in which they got there no longer "
         "matters. So keep only the cheaper of the two. That turns 87 billion orders into about 245,000 boxes.",
    recipe=dict(box="best[visited][last] is the cheapest way to start in A, visit exactly these cities, and stand in `last` now.",
                choice="Which city comes next?",
                start="best[{A}][A] = 0: you are at home and have paid nothing.",
                order="By the set of visited cities. Going on always adds a city, so every set is finished before it is used.",
                answer="All cities visited, plus the way home from the last one."),
    rule="best[visited~+~next][next]@now = the smallest best[visited][last]@b + cost(last,~next)",
    time="O(n² · 2ⁿ)", space="O(n · 2ⁿ)",
    why=intro("What can be forgotten.",
              ("Five cities. You have visited A, B, C and D, and stand in D. Only E is left.", five({0: "a", 1: "a", 2: "a", 3: "now"})),
              ("One way to get here: A, B, C, D. It cost 4 + 3 + 2 = 9.", five({0: "a", 1: "a", 2: "a", 3: "now"}, {0: "a", 1: "a", 2: "a"}, cost=9)),
              ("Another way: A, C, B, D. It cost 6 + 3 + 7 = 16. The same cities, the same place now.",
               five({0: "a", 1: "a", 2: "a", 3: "now"}, {3: "b", 4: "b", 1: "out", 5: "b"}, cost=16)),
              ("What comes next is the same for both: E, then home. The 16 can never catch up with the 9, so forget it for good.",
               five({0: "a", 1: "a", 2: "a", 3: "now", 4: "good"}, {0: "good", 1: "good", 2: "good", 6: "good", 3: "out", 5: "out"}, keep=9, forget=16),
               ask("Both ways stand in D and have visited A, B, C, D. Could the one that cost 16 still win?", "no",
                   ("yes", "From here on both have the same choices at the same prices, so the 7 it lost never come back."))),
              label="The key insight"),
    notes={"cpp": "A set of cities is one int: bit c is 1 if city c was visited. seen | 1 << next adds a city.",
           "java": "A set of cities is one int: bit c is 1 if city c was visited. seen | 1 << next adds a city.",
           "python": "A set of cities is one number: bit c is 1 if city c was visited. seen | 1 << next adds a city."},
    blocks={
        "table": text("At home, nothing paid", "One row for every set of cities, one column for the city you are in. A set is written as a number, one bit per city.",
                      "The bits make a set usable as a row number."),
        "states": text("Every set, every last city", "Goes through the sets as numbers: 1, 3, 5, ... Odd, because A is always visited.",
                       "Adding a city makes the number larger, so everything a row needs comes from rows before it.",
                       "Skipping the unreachable boxes keeps the large placeholder out of the sums."),
        "go": text("Go on to a new city", "Pay the way there. The new state is: one more city visited, standing in it.",
                   "If the state is already known for less, the cheaper one stays.",
                   "Forgetting the check for visited cities would allow visiting one twice."),
        "home": text("And back home", "Adds the way back to A from every possible last city, and takes the smallest.", None,
                     "Forgetting the way back gives the cheapest path, not the cheapest round trip."),
        "io": text("Read the input", "Reads the table of costs."),
    },
    frames={
        "table": lambda e: ("Each row is a set of visited cities, each column the city you are in now. At the start: only A visited, standing in A, 0 paid.",
                            tour(e.a, {(1, 0): "base"}, {0: "now"})),
        "states": lambda e: MERGE,
        "go": tour_go,
        "home": tour_home,
    },
    cases=[
        case("Example", "Four cities. The numbers on the lines are the costs.", [[0, 10, 15, 20], [10, 0, 35, 25], [15, 35, 0, 30], [20, 25, 30, 0]]),
        case("One-way prices", "There and back may cost different amounts: 1/8 between A and B means 1 from A to B and 8 back.", [[0, 1, 9], [8, 0, 2], [3, 7, 0]]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# House Robber III
# ═════════════════════════════════════════════════════════════════════════════

def plan(left, right):
    """Where each node stands: x by its order from left to right, y by its depth."""
    n, spots, order = len(left), {}, []

    def walk(i, depth):
        if i < n:
            walk(left[i], depth + 1)
            order.append(i)
            spots[i] = depth
            walk(right[i], depth + 1)

    walk(0, 0)
    deep, wide = max(spots.values()), max(1, n - 1)
    return [(order.index(i) / wide if n > 1 else .5, spots[i] / max(1, deep)) for i in range(n)], deep


def houses(v, done, tones=None, both=None, **extra):
    spots, deep = plan(v.left, v.right)
    n = len(v.money)
    edges = [(i, c, None) for i in range(n) for c in (v.left[i], v.right[i]) if c < n]
    subs = {i: f"{v.take[i]} / {v.leave[i]}" for i in range(n) if i in done}
    subs.update(both or {})
    return board(graph=graph([(x, y, v.money[i]) for i, (x, y) in enumerate(spots)], edges, tones, None, subs, height=62 + 58 * deep), **extra)


def kids(v, i):
    return [c for c in (v.left[i], v.right[i]) if c < len(v.money)]


def house_take(e):
    v, i = e.a, e.a.i
    n, below = len(v.money), kids(v, i)
    done = set(range(i + 1, n))
    m = v.money[i]
    if not below:
        return MERGE
    parts = " + ".join(f"{v.leave[c]}@a" for c in below)
    return (f"House {m}. ROB it: then the houses right below must be left alone. {m} plus their \"leave\" numbers: {' + '.join(map(str, [m] + [v.leave[c] for c in below]))} = {v.take[i]}.",
            houses(v, done, {i: "now", **{c: "a" for c in below}}, {i: f"{v.take[i]} / ?"}, formula=f"rob@now = {m} + {parts} = {v.take[i]}@now"),
            ask(f"Rob the house with {m}. The houses below say (rob / leave): {', '.join(f'{v.take[c]} / {v.leave[c]}' for c in below)}. How much is that together?", v.take[i],
                (m + sum(max(v.take[c], v.leave[c]) for c in below), "A house below may not be robbed now. Use its second number."), (m, "Houses further down can still be robbed.")))


def house_leave(e):
    v, i = e.a, e.a.i
    n, below = len(v.money), kids(v, i)
    done = set(range(i, n))
    m = v.money[i]
    if not below:
        return (f"House {m} has nothing below it. Rob it: {m}. Leave it: 0. Both numbers go under the house: rob / leave.", houses(v, done, {i: "now"}))
    best = [max(v.take[c], v.leave[c]) for c in below]
    return (f"LEAVE the house with {m}: then every house below is free to choose its better number. {' + '.join(map(str, best)) + ' = ' if len(best) > 1 else 'That is '}{v.leave[i]}.",
            houses(v, done, {i: "now", **{c: "b" for c in below}},
                   formula="leave@now = " + " + ".join(f"max({v.take[c]},{v.leave[c]})@b" for c in below) + f" = {v.leave[i]}@now"),
            ask(f"Leave the house with {m} alone. The houses below say (rob / leave): {', '.join(f'{v.take[c]} / {v.leave[c]}' for c in below)}. How much is that together?", v.leave[i],
                (sum(v.take[c] for c in below), "They are free to be robbed, but not forced to. Take the better number of each."),
                (sum(v.leave[c] for c in below), "They are free now. Take the better number of each.")))


def houses_done(e):
    v, n = e.b, len(e.b.money)
    robbed = []

    def walk(i, may):
        if i < n:
            rob = may and v.take[i] > v.leave[i]
            if rob:
                robbed.append(i)
            walk(v.left[i], not rob)
            walk(v.right[i], not rob)

    walk(0, True)
    everything = set(range(n))
    out = [(f"At the top: rob gives {v.take[0]}, leave gives {v.leave[0]}. The answer is the larger, {e.result}.", houses(v, everything, {0: "good"}, answer=e.result))]
    if n > 1:
        out.append((f"Walk down again to see the plan: {' + '.join(str(v.money[i]) for i in sorted(robbed))} = {e.result}. No two green houses are linked.",
                    houses(v, everything, {i: "good" for i in robbed}, answer=e.result)))
    return out


CHAIN = [(0.5, 0, 4), (0.35, 1 / 3, 1), (0.5, 2 / 3, 2), (0.65, 1, 3)]


def rope(tones=None, **extra):
    return board(graph=graph(CHAIN, [(0, 1, None), (1, 2, None), (2, 3, None)], tones, height=170), **extra)


explain(
    "House Robber III", "board", "rob",
    plain="The houses form a tree. Robbing two houses that are directly linked sets off the alarm. What is the most you can take?",
    slow="Asking at every house \"rob or leave?\" and starting over each time repeats the work for the grandchildren again and again.",
    idea="Let every house report two numbers to the house above it: the most from here down if this house IS robbed, and the most if it is NOT. With these two numbers "
         "the house above can make both of its own decisions at once.",
    recipe=dict(box="Two numbers per house: rob and leave, the most money from this house and everything below it.",
                choice="Rob the house: the ones below must be left. Leave it: each one below picks its better number.",
                start="A missing house gives 0 and 0.",
                order="From the bottom of the tree to the top.",
                answer="The larger number at the top."),
    rule="rob@now = money + leave~of~each~child@a ; leave@now = better~number~of~each~child@b",
    time="O(n)", space="O(n)",
    why=intro("Why robbing every second level fails.",
              ("Four houses in a line. The simple plan: rob every second level.", rope()),
              ("Levels 1 and 3 give 4 + 2 = 6.", rope({0: "a", 2: "a"}, total=6)),
              ("Levels 2 and 4 give 1 + 3 = 4.", rope({1: "b", 3: "b"}, total=4)),
              ("But the first and the last house together give 7. Two houses in a row are left alone, and that is allowed.", rope({0: "good", 3: "good"}, total=7),
               ask("What is the most here: 4, 1, 2, 3 in a line?", 7, (6, "4 + 2 follows every second level. Look at the two ends."))),
              ("So \"leave this house\" must not mean \"rob the ones below\". It only means they are free to choose. That is why each house reports two numbers.",
               rope({0: "good", 1: "out", 2: "out", 3: "good"})),
              label="The trap"),
    notes={"cpp": "In level order a child always has a larger number than its parent. Counting down visits all children first, without recursion.",
           "java": "In level order a child always has a larger number than its parent. Counting down visits all children first, without recursion.",
           "python": "In level order a child always has a larger number than its parent. A recursive solution would hit Python's limit on a tree 10,000 deep."},
    blocks={
        "start": text("Two numbers per house", "One extra place at the end stands for a missing house and keeps the value 0.",
                      "With it, houses with one child or none need no special case."),
        "loop": text("From the bottom up", "Houses are numbered level by level, so going backwards meets every child before its parent."),
        "take": text("Rob this house", "Its money, plus the \"leave\" numbers of the houses right below.",
                     None, "Adding the best of the children here would rob two linked houses."),
        "leave": text("Leave this house", "Each house right below is free, so it contributes its better number.",
                      None, "Adding only their \"rob\" numbers forces them to be robbed. They are free, not forced."),
        "done": text("The better plan at the top", "Returns the larger of the two numbers of the first house."),
        "io": text("Read the tree", "Numbers the houses level by level and notes the children of each."),
    },
    frames={
        "start": lambda e: ("Every house will get two numbers: the most from here down if it is robbed, and if it is left alone. Start at the bottom.", houses(e.a, set())),
        "loop": lambda e: MERGE,
        "take": house_take,
        "leave": house_leave,
        "done": houses_done,
    },
    cases=[
        case("Example", "Under each house: rob / leave.", [3, 4, 5, 1, 3, None, 1]),
        case("Skip two levels", "The line from the introduction: the two ends win.", [4, 1, None, None, 2, None, 3]),
        case("One house", "Rob it.", [7]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Count Numbers with a Given Digit Sum
# ═════════════════════════════════════════════════════════════════════════════

def digits(v, k, t, tones=None, row=None, **extra):
    m = v.m
    return board(grid("n", list(v.n), "n", tones=row),
                 grid("free", upto(v.free, k, t), "free[k][t]: how many ways k free digits add up to t", cols=range(v.s + 1),
                      heads=[plural(r, "digit") for r in range(m)], tones=tones), **extra)


def digit_table(e):
    shown_digit.clear()
    return ("First a helper table that has nothing to do with n: how many ways can k free digits add up to t? With no digits only the sum 0 works.",
            digits(e.a, 0, e.a.s, {(0, 0): "base"}))


def digit_fill(e):
    v, k, t = e.a, e.a.k, e.a.t
    if getattr(e.b, "t", None) == t:
        return None  # the inner loop has ended
    top = min(9, t)
    parts = [v.free[k - 1][t - x] for x in range(top + 1)]
    said = (f"One free digit can only be {t} itself: 1 way." if k == 1 and t < 10 else
            f"One digit is at most 9, so it can never be {t}: 0 ways." if k == 1 else
            f"{k} digits with the sum 0: all of them must be 0, so 1 way." if t == 0 else
            f"{k} digits with the sum {t}. The first digit may be 0 to {top}; the rest must make up what is missing. Add those boxes of the row above: {v.free[k][t]}.")
    return (said, digits(v, k, t, {(k, t): "now", **{(k - 1, t - x): "a" for x in range(top + 1)}}, now=("free", k, t),
                         formula=f"free[{k}][{t}]@now = {' + '.join(f'{p}@a' for p in parts)} = {v.free[k][t]}@now" if len(parts) <= 6 else None),
            ask(f"{plural(k, 'digit')} should add up to {t}. How many ways are there?", v.free[k][t],
                (v.free[k][t] + 1, "Count again: the first digit goes from 0 up to " + str(top) + "."), (parts[-1], "That is only the case where the first digit is 0 more or less. Add all of them."))
            if k > 1 else None)


shown_digit = {}


def pattern(v, i, x):
    return v.n[:i] + str(x) + "_" * (v.m - 1 - i)


def digit_smaller(e):
    v, i = e.a, e.a.i
    if shown_digit.get("i") == i:
        return None  # one step for the whole loop, shown in its first round
    shown_digit["i"] = i
    full = (v.m - 1, v.s)
    choices = list(range(min(v.d, v.left + 1)))
    row = {**{k: "good" for k in range(i)}, i: "now"}
    before = e.b.total
    if not v.d:
        return (f"Digit {i + 1} of n is 0. Nothing is smaller than 0, so no number can drop below n here.", digits(v, *full, {}, row, still_needed=v.left, total=v.total))
    gains = [v.free[v.rest][v.left - x] for x in choices]
    shown = ", ".join(f"{pattern(v, i, x)}: {g}" for x, g in zip(choices, gains))
    same = f"Digits so far equal to n ({v.n[:i]}). " if i else ""
    said = (f"{same}Put something smaller than {v.d} here, and the other {plural(v.rest, 'digit')} {'is' if v.rest == 1 else 'are'} free. {shown}. "
            f"Add {sum(gains)}.") if v.rest else f"{same}The last digit may be smaller than {v.d}. It has to be exactly {v.left}: {'possible, add 1' if sum(gains) else 'not possible, add 0'}."
    return (said, digits(v, *full, {(v.rest, v.left - x): "a" for x in choices}, row, still_needed=v.left, total=before + sum(gains)),
            ask(f"The first digit is chosen as {choices[-1]}, and {plural(v.rest, 'digit')} {'is' if v.rest == 1 else 'are'} free. Together they must add up to {v.left - choices[-1]}. How many numbers are that?", gains[-1],
                (v.free[v.rest][v.left], f"The {choices[-1]} has used up part of the sum. Look at {v.left - choices[-1]}, not {v.left}."),
                (10 ** v.rest, "Not every number counts, only those with the right digit sum.")) if v.rest and choices[-1] else None)


def digit_follow(e):
    v, i = e.a, e.a.i
    full = (v.m - 1, v.s)
    row = {k: "good" for k in range(i + 1)}
    if e.returned:
        return (f"Take the digit {v.d} itself: that is more than the {e.b.left} still needed. {'So n itself does not count' if i == v.m - 1 else f'No number starting with {v.n[:i + 1]} can work, so stop'}. The answer is {e.result}.",
                digits(v, *full, {}, {**row, i: "bad"}, answer=e.result))
    return (f"Now take the digit {v.d} itself and stay equal to n. {v.left} of the sum is still needed.", digits(v, *full, {}, row, still_needed=v.left, total=v.total))


def digit_done(e):
    v = e.b
    full = (v.m - 1, v.s)
    row = {k: "good" if v.left == 0 else "bad" for k in range(v.m)}
    end = "n itself has the right digit sum, so it counts as well: add 1." if v.left == 0 else f"n itself has the wrong digit sum ({v.left} is missing), so it does not count."
    out = [(f"{end} The answer is {e.result}.", digits(v, *full, {}, row, answer=e.result))]
    found = [str(x) for x in range(1, int(v.n) + 1) if sum(map(int, str(x))) == v.s] if len(v.n) < 5 else []
    if 0 < len(found) <= 14:
        out.append((f"To check, here they all are: {len(found)}.", digits(v, *full, {}, row, answer=e.result, out=[" ".join(found)])))
    return out


explain(
    "Count Numbers with a Given Digit Sum", "board", "count_numbers",
    plain="How many whole numbers from 1 to n have digits that add up to s? For example 103 has the digit sum 4.",
    slow="Going through all numbers up to 10^18 would take a computer decades.",
    idea="Write down a number digit by digit and compare it with n. At some digit it becomes smaller than n for the first time. From there on, all further digits are free. "
         "And how many ways free digits have to reach a sum can be counted once, in a small table.",
    recipe=dict(box="free[k][t] is how many ways k digits, each 0 to 9, can add up to t.",
                choice="What is the first of the k digits? The others must make up the rest.",
                start="free[0][0] = 1: no digits, sum 0.",
                order="One more digit in each row. Afterwards walk along the digits of n once.",
                answer="The sum over all places where a number can first drop below n, plus 1 if n itself fits."),
    rule="free[k][t]@now = free[k-1][t]@a + free[k-1][t-1]@a + ... + free[k-1][t-9]@a",
    time="O(digits · s · 10)", space="O(digits · s)",
    why=intro("How all numbers up to n fall into a few groups.",
              ("Take n = 213. Every number below it is smaller at some first digit. Either the first digit is 0 or 1, and then the other two are free.",
               board(grid("x", [["0", "_", "_"], ["1", "_", "_"], ["", "", ""], ["", "", ""]], "all numbers up to 213",
                          tones={(0, 0): "now", (1, 0): "now", (0, 1): "a", (0, 2): "a", (1, 1): "a", (1, 2): "a"}))),
              ("Or it starts with 2 like n, and the second digit is smaller than 1. So it is 0, and the last digit is free.",
               board(grid("x", [["0", "_", "_"], ["1", "_", "_"], ["2", "0", "_"], ["", "", ""]], "all numbers up to 213",
                          tones={(0, 0): "now", (1, 0): "now", (0, 1): "a", (0, 2): "a", (1, 1): "a", (1, 2): "a", (2, 0): "good", (2, 1): "now", (2, 2): "a"}))),
              ("Or it starts with 21, and the last digit is 0, 1 or 2. Only n itself is left. That is all: four groups cover all 214 numbers.",
               board(grid("x", [["0", "_", "_"], ["1", "_", "_"], ["2", "0", "_"], ["2", "1", "0-2"]], "all numbers up to 213",
                          tones={(0, 0): "now", (1, 0): "now", (0, 1): "a", (0, 2): "a", (1, 1): "a", (1, 2): "a", (2, 0): "good", (2, 1): "now", (2, 2): "a",
                                 (3, 0): "good", (3, 1): "good", (3, 2): "now"})),
               ask("A number starts with 1 and has three digits. n is 213. What may the other two digits be?", "anything", ("at most 13", "It is already smaller than n because of the 1. The rest cannot change that."))),
              ("Even for a number with 18 digits there are fewer than 200 such groups. For each one, the blue free digits are looked up in a table.",
               board(grid("x", [["0", "_", "_"], ["1", "_", "_"], ["2", "0", "_"], ["2", "1", "0-2"]], "all numbers up to 213",
                          tones={(0, 1): "a", (0, 2): "a", (1, 1): "a", (1, 2): "a", (2, 2): "a"}))),
              label="The key insight"),
    notes={"cpp": "n is read as text, because its digits are what matters. The counts need long long.",
           "java": "n is read as text, because its digits are what matters. The counts need long.",
           "python": "n stays a string, because its digits are what matters."},
    blocks={
        "table": text("No digits", "With no digits only the sum 0 is possible, in one way."),
        "fill": text("One more free digit", "Tries every first digit from 0 to 9. The remaining digits must make up the rest of the sum.",
                     "Zeros at the front are fine: 007 is just the number 7, so all lengths are counted together."),
        "digit": text("Walk along n", "left is how much of the sum is still needed while all digits so far equal those of n."),
        "smaller": text("Drop below n here", "For every digit smaller than the one in n, all later digits are free: look them up.",
                        "A number is smaller than n exactly if it has a first digit that is smaller. So each number is counted in one place only.",
                        "Including the digit of n itself here would count numbers larger than n."),
        "follow": text("Or stay equal to n", "Use up the digit of n and go on. If the sum is already too large, stop."),
        "done": text("n itself", "If nothing is left of the sum, n counts too."),
        "io": text("Read the input", "Reads n as text and s as a number."),
    },
    frames={
        "table": digit_table,
        "fill": digit_fill,
        "digit": lambda e: MERGE,
        "smaller": digit_smaller,
        "follow": digit_follow,
        "done": digit_done,
    },
    cases=[
        case("Example", "All numbers up to 213 with the digit sum 4.", 213, 4),
        case("n counts too", "20 has the digit sum 2 itself.", 20, 2),
        case("Too much to ask", "No number up to 12 has digits that add up to 11.", 12, 11),
    ])
