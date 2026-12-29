"""Greedy solutions that need one look at each place, or two."""
from board import ask, board, graph, grid, intro, marks
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import memory, names, opening, ring


def past(n, extra=None):
    return {**{k: "out" for k in range(n)}, **(extra or {})}


# ═════════════════════════════════════════════════════════════════════════════
# Best Time to Buy and Sell Stock
# ═════════════════════════════════════════════════════════════════════════════

def market(prices, day, low, tones=None, **values):
    n = len(prices)
    colours = past(max(0, day), {**({low: "a"} if low is not None else {}), **({day: "now"} if 0 <= day < n else {}), **(tones or {})})
    places = {"buy": low, "today": day if 0 <= day < n else None}
    under = marks(n, places, memory.get("under"), {"buy": "a", "today": "now"}, rows=("buy", "today"))
    memory["under"] = {k: v for k, v in places.items() if v is not None}
    return board(grid("p", prices, "the price on each day", cols=range(n), tones=colours, look="bars"), under, **values)


def stock_start(e):
    v = e.a
    memory.update(low=0, day=-1, pair=None)
    return "Go through the days once. Two things are enough to remember: the cheapest price so far, and the best profit so far.", market(v.prices, -1, None, best=0)


def stock_sell(e):
    v, b = e.a, e.b
    memory["day"] += 1
    day = memory["day"]
    if day == 0:
        return MERGE
    low, profit = v.cheapest, v.price - v.cheapest
    quiz = ask(f"The price today is {v.price}, the cheapest one before was {low}. What is the best profit if you sell today?", max(0, profit), (v.price, f"You paid {low} for it."), (v.price - v.prices[day - 1], "Buy on the cheapest day, not yesterday.")) if v.price > low and day > 1 else None
    if v.best > b.best:
        memory["pair"] = memory["low"], day
        return f"Day {day}: the price is {v.price}. Bought for {low} on day {memory['low']}, that is a profit of {v.price} - {low} = {profit}. A new record!", market(v.prices, day, memory["low"], best=v.best), quiz
    if profit <= 0:
        return f"Day {day}: the price is {v.price}. Selling for that brings nothing, because it was never cheaper before.", market(v.prices, day, memory["low"], best=v.best)
    return f"Day {day}: the price is {v.price}. Selling today would bring {v.price} - {low} = {profit}. That does not beat {v.best}.", market(v.prices, day, memory["low"], best=v.best), quiz


def stock_buy(e):
    v, b = e.a, e.b
    day = memory["day"]
    if day == 0:
        return f"Day 0: there is no earlier day to buy on. {v.price} is the cheapest price so far.", market(v.prices, 0, 0, best=v.best)
    if v.cheapest == b.cheapest:
        return MERGE
    memory["low"] = day
    return f"{v.price} is cheaper than {b.cheapest}. For every later day it is better to have bought today, so forget the old price. The record of {v.best} stays.", market(v.prices, day, day, best=v.best)


def stock_done(e):
    prices = e.b.prices
    if not memory["pair"]:
        return "No sale would have made a profit. So do not trade at all: 0.", market(prices, len(prices), None, answer=0)
    a, z = memory["pair"]
    return f"Buy on day {a} for {prices[a]}, sell on day {z} for {prices[z]}: {e.result}.", market(prices, len(prices), None, {a: "good", z: "good"}, answer=e.result)


def chart(tones, **values):
    memory.clear()
    return board(grid("p", [7, 1, 5, 3, 6, 4], "the price on each day", cols=range(6), look="bars", tones=tones), **values)


explain(
    "Best Time to Buy and Sell Stock", "board", "best_profit",
    plain="Buy on one day, sell on a later one. What is the largest profit?",
    slow="Comparing every pair of days: 5 billion pairs for 100,000 days.",
    idea="Suppose you sell today. Then you would like to have bought on the cheapest day before. So walk through the days, remember the cheapest price so far, and for each day work out what selling would bring.",
    recipe=dict(keep="The cheapest price so far, and the best profit so far.", start="The first price, and a profit of 0.", step="What would selling today bring? Then: is today cheaper than all days before?",
                why="The best trade sells on SOME day. We work out the best purchase for each possible day, so we cannot miss it.", answer="The best profit, 0 if no trade pays off."),
    time="O(n)", space="O(1)", legend={"now": "today", "a": "the cheapest so far", "good": "the best trade", "out": "in the past", "bad": "not possible"},
    why=intro("Suppose you sell today.",
              ("The lowest price is 1, the highest one is 7. A profit of 6? No: the 7 comes first, and you must buy before you sell.", chart({0: "bad", 1: "bad"})),
              ("So ask differently. Suppose you sell on day 4 for 6. When should you have bought? On the cheapest day BEFORE: day 1, for 1. Profit 5.", chart({4: "now", 1: "a"}, profit="6 - 1 = 5")),
              ("Ask that for every day, and take the best answer. You need not search for the cheapest day each time: remember it while walking.", chart({5: "now", 1: "a"}, profit="4 - 1 = 3"),
               ask("A new price is cheaper than all before. Which of the old prices do you still need?", "none", ("all of them", "Whoever sells later is better off with the new one."), ("the second cheapest", "Only the cheapest one matters."))),
              label="The key insight"),
    notes={"cpp": "best starts at 0, so a loss is never the answer.", "java": "best starts at 0, so a loss is never the answer.", "python": "best starts at 0, so a loss is never the answer."},
    blocks={
        "start": text("Nothing traded yet", "The first price is the cheapest so far, the profit is 0."),
        "sell": text("What if we sell today?", "The price of today minus the cheapest one before."),
        "buy": text("A better day to buy?", "Is today cheaper than all days before?"),
        "done": text("The best profit", "The best answer over all days."),
        "io": text("Read the input", "Reads the prices."),
    },
    frames={"start": opening("best")(stock_start), "sell": stock_sell, "buy": stock_buy, "done": stock_done},
    cases=[
        case("Example", "Buy for 1, sell for 6.", [7, 1, 5, 3, 6, 4]),
        case("Only falling", "Every trade would lose money.", [7, 6, 4, 3, 1]),
        case("Cheaper, but too late", "The lowest price does not lead to the best trade.", [3, 9, 1, 5]),
        case("One day", "There is no later day to sell on.", [5]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Jump Game
# ═════════════════════════════════════════════════════════════════════════════

def reach_view(nums, i, far, tones=None, arrow=None, **values):
    n = len(nums)
    colours = {k: "a" for k in range(min(n - 1, far) + 1)}
    if i is not None:
        colours[i] = "now"
    colours.update(tones or {})
    places = {"here": i, "far": min(far, n - 1)}
    under = marks(n, places, memory.get("under"), {"here": "now", "far": "a"}, rows=("here", "far"))
    memory["under"] = {k: v for k, v in places.items() if v is not None}
    links = [(("nums", i), ("nums", min(n - 1, arrow)), "now")] if arrow is not None and arrow > i else []
    return board(grid("nums", nums, "nums: how far you may jump from each place", cols=range(n), tones=colours), under, links=links, far=far, **values)


def jump_start(e):
    return "You stand at place 0. Blue marks the places you can get to. At first that is only place 0 itself.", reach_view(e.a.nums, None, 0)


def jump_stuck(e):
    if not e.returned:
        return MERGE
    v = e.a
    return (f"Place {v.i} lies beyond {v.far}. Nobody gets past place {v.far}, so the end is out of reach: false.", reach_view(v.nums, None, v.far, {k: "bad" for k in range(v.i, len(v.nums))}, answer="false"),
            ask(f"The farthest place we can get to is {v.far}, and now it is the turn of place {v.i}. What does that mean?", "we are stuck", ("jump from place " + str(v.i), "We cannot get there in the first place."), ("start again", "All ways up to here have been considered.")))


def jump_reach(e):
    v, b = e.a, e.b
    to = v.i + v.x
    n = len(v.nums)
    said = f"Place {v.i} can be reached. From here you may go up to {v.x} further, so to place {v.i} + {v.x} = {to}. "
    if v.far > b.far:
        said += f"That is farther than {b.far}: a new record" + (", and the end is within reach!" if to >= n - 1 and b.far < n - 1 else ".")
    else:
        said += f"No farther than {b.far}."
    return (said, reach_view(v.nums, v.i, v.far, arrow=to),
            ask(f"Place {v.i} holds {v.x}. How far can you get from here?", f"to place {to}", (f"to place {v.x}", f"The jump begins at place {v.i}, not at 0."), (f"to place {to + 1}", "One too far.")) if v.i else None)


def jump_done(e):
    n = len(e.b.nums)
    return f"Every place could be reached, the last one, {n - 1}, too: true.", reach_view(e.b.nums, None, e.b.far, {n - 1: "good"}, answer="true")


def spots(nums, tones, links=(), title="nums: how far you may jump from each place", **values):
    memory.clear()
    return board(grid("nums", nums, title, cols=range(len(nums)), tones=tones), links=[(("nums", a), ("nums", b), t) for a, b, t in links], **values)


HOPS = [2, 3, 1, 1, 4]

explain(
    "Jump Game", "board", "can_reach",
    plain="Each place says how far you may jump from there. Can you get to the last place?",
    slow="Trying every sequence of jumps: their number can double with every place.",
    idea="You may jump UP TO that far. So if you can get to place 7, you can get to every place before it as well. The places you can reach have no holes, and a single number describes them all: the farthest one.",
    recipe=dict(keep="The farthest place that can be reached.", start="Place 0.", step="Can this place be reached at all? Then see how far you get from here.",
                why="Everything up to the farthest place can be reached. So a place beyond it is out of reach, and everything after it, too.", answer="true if no place was out of reach."),
    time="O(n)", space="O(1)", legend={"now": "we stand here", "a": "can be reached", "good": "the goal", "bad": "out of reach"},
    why=intro("Reachable places have no holes.",
              ("From place 0 you may jump up to 2 further: to place 1 or to place 2. Which one is right? You would have to try both, and again at each place.", spots(HOPS, {0: "now", 1: "a", 2: "a"}, [(0, 1, "a"), (0, 2, "a")])),
              ("But you need not choose! Place 1 allows a jump up to place 4. Then 2, 3 and 4 can all be reached. There is never a hole in between.", spots(HOPS, {0: "a", 1: "now", 2: "a", 3: "a", 4: "good"}, [(1, 4, "now")]),
               ask("You can get to place 6 with one jump from place 2. What about place 5?", "you can get there, too", ("only if its number is large enough", "Its number tells how far you get FROM there."), ("not necessarily", "Up to 4 further also means 3 further."))),
              ("So one number is enough: how far can we get? Walk through the places and let this number grow. If you ever stand beyond it, you are stuck.", spots(HOPS, {k: "a" for k in range(5)}, far=4)),
              label="The key insight"),
    notes={"cpp": "i + nums[i] is at most 200,000, so it fits into an int.", "java": "i + nums[i] is at most 200,000, so it fits into an int.", "python": "enumerate gives the place and its number together."},
    blocks={
        "start": text("Only the first place", "Nothing beyond place 0 has been reached yet."),
        "stuck": text("Are we stuck?", "If this place lies beyond the farthest one, there is no way to get here."),
        "reach": text("How far do we get from here?", "The place plus its number. The largest such value is kept."),
        "done": text("The end is reachable", "No place was out of reach, so the last one was not either."),
        "io": text("Read the input", "Reads the numbers."),
    },
    frames={"start": opening("far")(jump_start), "stuck": jump_stuck, "reach": jump_reach, "done": jump_done},
    cases=[
        case("Example", "Place 1 opens the way to the end.", HOPS),
        case("Stuck at a zero", "All ways lead to place 3, and from there nowhere.", [3, 2, 1, 0, 4]),
        case("Over the zero", "A zero does no harm if you can jump over it.", [2, 0, 0]),
        case("One place", "You are there already.", [0]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Jump Game II
# ═════════════════════════════════════════════════════════════════════════════

def wave_view(nums, i, end, far, arrow=None, tones=None, **values):
    n = len(nums)
    level = memory["level"]
    now = max(level.values())
    colours = {k: "out" if l < now else "a" for k, l in level.items()}
    colours.update({k: "b" for k in range(end + 1, min(far, n - 1) + 1)})
    if i is not None:
        colours[i] = "now"
    colours.update(tones or {})
    links = [(("nums", i), ("nums", min(n - 1, arrow)), "now")] if arrow is not None and min(n - 1, arrow) > i else []
    return board(grid("nums", nums, "nums: how far you may jump from each place", cols=range(n), tones=colours),
                 grid("jumps", [level.get(k) for k in range(n)], "the smallest number of jumps to each place", tones={k: "good" for k in range(n) if (tones or {}).get(k) == "good"}), links=links, **values)


def fewest_start(e):
    memory["level"] = {0: 0}
    n = len(e.a.nums)
    return ("There is only one place, and you stand on it." if n == 1 else "You stand at place 0. That takes 0 jumps."), wave_view(e.a.nums, None, 0, 0, jumps=0)


def fewest_reach(e):
    v = e.a
    to = v.i + v.nums[v.i]
    return (f"From place {v.i} you get up to {v.i} + {v.nums[v.i]} = {to}. " + (f"So far, the next jump leads up to place {v.far}." if v.far == to else f"But another place of this group already gets to {v.far}."), wave_view(v.nums, v.i, v.end, v.far, to, jumps=v.jumps),
            ask(f"The best jump so far leads to place {e.b.far}, and place {v.i} gets to {to}. How far does the next jump lead?", v.far, (e.b.far if v.far != e.b.far else to, "Take the farther one."), (e.b.far + to, "You jump only once.")) if v.i and e.b.far > v.i else None)


def fewest_jump(e):
    v, b = e.a, e.b
    if v.jumps == b.jumps:
        return MERGE
    n = len(v.nums)
    fresh = range(b.end + 1, min(v.far, n - 1) + 1)
    memory["level"].update({k: v.jumps for k in fresh})
    alone = v.jumps == 1 or list(memory["level"].values()).count(b.jumps) == 1
    places = f"place {fresh[0]}" if len(fresh) == 1 else f"the places {fresh[0]} {'and' if len(fresh) == 2 else 'to'} {fresh[-1]}"
    head = f"Place {v.i} is the only place we reach with {plural(b.jumps, 'jump')}." if alone else f"Place {v.i} is the last place we reach with {plural(b.jumps, 'jump')}. Now we know the best jump out of this group."
    return (f"{head} One more jump is unavoidable: jump number {v.jumps} leads to {places}" + (", so to the end." if v.far >= n - 1 else "."), wave_view(v.nums, None, v.end, v.far, jumps=v.jumps))


def fewest_done(e):
    n = len(e.b.nums)
    return f"The last place, {n - 1}, needs {plural(e.result, 'jump')}." if n > 1 else "No jump is needed: 0.", wave_view(e.b.nums, None, n - 1, n - 1, None, {n - 1: "good"}, answer=e.result)


explain(
    "Jump Game II", "board", "fewest_jumps",
    plain="Each place says how far you may jump from there. How few jumps get you to the last place?",
    slow="Trying every sequence of jumps: their number can double with every place.",
    idea="Sort the places into groups: those you reach with one jump, those that need two, and so on. Each group is one block without holes. The next group ends where the best jump out of this group leads. So walk through once and count the groups.",
    recipe=dict(keep="Where the current group ends, and how far the next jump can lead.", start="Group 0 is place 0 alone.", step="How far do we get from here? At the end of a group: count one jump, and the next group begins.",
                why="A place gets its number from the FIRST group that reaches it. Fewer jumps are impossible, because no earlier group got that far.", answer="The number of the group in which the last place lies."),
    time="O(n)", space="O(1)", legend={"now": "we look from here", "a": "the current group", "b": "within reach of the next jump", "out": "earlier groups", "good": "the goal"},
    why=intro("Do not jump. Think in groups.",
              ("Jumping as far as possible sounds clever: from place 0 to place 2. But place 2 allows only one step, and in the end you need 3 jumps.", spots(HOPS, {0: "a", 2: "now"}, [(0, 2, "now"), (2, 3, "a"), (3, 4, "a")], jumps=3)),
              ("Place 1 is nearer, but it leads to the end at once: 2 jumps. So what counts is not the place itself, but how far you get FROM it.", spots(HOPS, {0: "a", 1: "now", 4: "good"}, [(0, 1, "now"), (1, 4, "now")], jumps=2)),
              ("So do not choose yet. With one jump you reach the places 1 and 2: that is a group. The best of them leads to place 4, so the next group reaches up to there.", spots(HOPS, {0: "out", 1: "a", 2: "a", 3: "b", 4: "b"}),
               ask("The places 3 to 6 need 2 jumps. From them, you get to 8, 5, 11 and 9. Up to where does the next group reach?", 11, (9, "Place 5 gets you to 11."), (8, "That is only the first place of the group."))),
              label="The key insight"),
    notes={"cpp": "The loop ends before the last place: once you are there, no jump is needed.", "java": "The loop ends before the last place: once you are there, no jump is needed.", "python": "range(len(nums) - 1) leaves out the last place: once you are there, no jump is needed."},
    blocks={
        "start": text("Group 0", "Place 0, reached without a jump."),
        "reach": text("How far from here?", "The farthest place that one more jump can lead to."),
        "jump": text("The end of the group", "Every place of the group has been looked at, so one more jump is needed.", None, "Looking at the last place, too, could count a jump that nobody needs."),
        "done": text("The number of jumps", "The last place lies in the group that was counted last."),
        "io": text("Read the input", "Reads the numbers."),
    },
    frames={"start": opening("far")(fewest_start), "reach": fewest_reach, "jump": fewest_jump, "done": fewest_done},
    cases=[
        case("Example", "The shorter first jump is the better one.", HOPS),
        case("Look before you leap", "The best place of the group is not the farthest one.", [4, 1, 1, 3, 1, 1, 1]),
        case("Step by step", "Each jump leads only one further.", [1, 1, 1, 1]),
        case("One place", "Nothing to do.", [5]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Gas Station
# ═════════════════════════════════════════════════════════════════════════════

def signed(x):
    return f"+{x}" if x > 0 else str(x)


def road(gas, cost, start, here=None, tones=None, driven=(), **values):
    n = len(gas)
    gain = [g - c for g, c in zip(gas, cost)]
    colours = {**({start: "a"} if start is not None and start < n else {}), **({here: "now"} if here is not None else {}), **(tones or {})}
    edges = [(i, (i + 1) % n, None) for i in range(n)] if n > 1 else []
    circle = graph([(x, y, i) for i, (x, y) in enumerate(ring(n))], edges, colours, {i: "now" if i == here else "a" for i in driven}, {i: signed(g) for i, g in enumerate(gain)}, 170 if n > 1 else 50, "all")
    return board(grid("g", [gas, cost, [signed(g) for g in gain]], None, heads=["gas", "cost", "gain"], cols=range(n), tones={(r, i): t for i, t in colours.items() for r in range(3)}), graph=circle, **values)


def gas_start(e):
    v = e.a
    return "At each station you get gas and then pay for the drive to the next one. What counts is the difference, the gain. Begin at station 0 with an empty tank.", road(v.gas, v.cost, 0, tank=0, total=0)


def gas_drive(e):
    v, b = e.a, e.b
    g = v.gas[v.i] - v.cost[v.i]
    nxt = (v.i + 1) % len(v.gas)
    first = v.i == v.start
    return (f"Station {v.i}: fill in {v.gas[v.i]}, the drive to station {nxt} costs {v.cost[v.i]}. " + (f"The tank was empty, now it holds {v.tank}" if first else f"The tank goes from {b.tank} to {v.tank}") + (". That is not enough to get there!" if v.tank < 0 else "."), road(v.gas, v.cost, v.start, v.i, {v.i: "bad"} if v.tank < 0 else None, range(v.start, v.i + 1), tank=v.tank, total=v.total),
            ask(f"The tank holds {b.tank}. Station {v.i} gives {v.gas[v.i]}, the drive costs {v.cost[v.i]}. What is left?", v.tank, (b.tank + v.gas[v.i], "The drive has to be paid."), (g, f"There were {b.tank} in the tank already.")) if not first and b.tank else None)


def gas_empty(e):
    v, b = e.a, e.b
    if v.start == b.start:
        return MERGE
    if b.start == v.i:
        said = f"Starting at station {v.i} does not work."
    else:
        between = "Station " + str(v.i) if v.i == b.start + 1 else f"The stations {b.start + 1} to {v.i}"
        said = f"Starting at station {b.start} does not work. {between} would be no better: we came there with 0 or more in the tank, and with an empty tank it is even harder."
    n = len(v.gas)
    said += f" So the next candidate is station {v.start}, with an empty tank." if v.start < n else " No candidate is left."
    return (said, road(v.gas, v.cost, v.start, None, {k: "bad" for k in range(v.start)}, tank=0, total=v.total),
            ask(f"Starting at {b.start}, the tank runs dry at station {v.i}. Where should we try next?", f"at station {v.i + 1}" if v.start < n else "nowhere", (f"at station {b.start + 1}", "You would get to the same spot with even less gas."), ("the station with the most gas", "The cost counts as well.")) if v.i > b.start else None)


def gas_done(e):
    v = e.b
    n = len(v.gas)
    if e.result < 0:
        return f"All gains together are {v.total}. The whole circle costs more than all stations give. So no start can work: -1.", road(v.gas, v.cost, None, None, {k: "bad" for k in range(n)}, total=v.total, answer=-1)
    return f"All gains together are {v.total}, not negative, so the circle can be done. " + (f"All stations before {e.result} are ruled out, so {e.result} is the one." if e.result else "Station 0 was never ruled out, so it is the one."), road(v.gas, v.cost, None, None, {e.result: "good"}, range(n) if n > 1 else (), total=v.total, answer=e.result)


GAS, COST = [1, 2, 3, 4, 5], [3, 4, 5, 1, 2]

explain(
    "Gas Station", "board", "best_start",
    plain="Stations on a circular road give gas, and each drive costs some. Where can you start with an empty tank and get all the way round?",
    slow="Driving the whole circle from each station: 10 billion steps for 100,000 stations.",
    idea="If you start at A and run dry at B, then no station between A and B works either: you would come there with even less gas. So skip them all and try the one after B. And whether it is possible at all is shown by the sum of all gains.",
    recipe=dict(keep="The candidate, its tank, and the sum of all gains.", start="Station 0 with an empty tank.", step="Add gas minus cost. If the tank gets below 0: the next station is the new candidate.",
                why="If the sum is not negative, some start works. All others have been ruled out, so it is the candidate that is left.", answer="The candidate, or -1 if the sum is negative."),
    time="O(n)", space="O(1)", legend={"now": "we drive from here", "a": "the candidate and its way", "bad": "ruled out", "good": "the answer"},
    why=intro("One failure rules out many.",
              ("At each station only the difference matters: gas minus cost, written under the circles. Station 0 gives 1 and costs 3, so you lose 2.", road(GAS, COST, None, None, {0: "now"})),
              ("Suppose you start at A, pass X, Y and Z, and run dry at B. Could X have been a better start? You came to X with 0 or MORE in the tank. Starting there, you have exactly 0.", road(GAS, COST, None, None, {0: "bad", 1: "bad", 2: "bad"}),
               ask("You started at station 2 and ran dry at station 6. Which stations are ruled out?", "2, 3, 4, 5 and 6", ("only 2", "Between them, you had at least as much gas as with an empty start."), ("2 and 6", "3, 4 and 5 are ruled out for the same reason."))),
              ("And when is it possible at all? When all stations together give at least as much as all drives cost. Here: -2 -2 -2 +3 +3 = 0. Just enough.", road(GAS, COST, None, None, {3: "good"}, range(5), total=0)),
              label="The key insight"),
    notes={"cpp": "The largest sum is 100,000 · 10,000 = 10^9, which fits into an int.", "java": "The largest sum is 100,000 · 10,000 = 10^9, which fits into an int.", "python": "One loop is enough. Nobody has to drive around the circle a second time."},
    blocks={
        "start": text("Begin at station 0", "Tank and sum are 0."),
        "drive": text("Fill up and drive on", "Gas comes in, the cost goes out. The sum of all gains is kept as well."),
        "empty": text("Did the tank run dry?", "Then the candidate and all stations up to here are ruled out.", None, "Trying the very next station instead would take n · n steps."),
        "done": text("Is it possible at all?", "If all gains together are not negative, the last candidate works."),
        "io": text("Read the input", "Reads both arrays."),
    },
    frames={"start": opening("total")(gas_start), "drive": gas_drive, "empty": gas_empty, "done": gas_done},
    cases=[
        case("Example", "Three candidates fail, station 3 works.", GAS, COST),
        case("Skipping stations", "Station 0 fails at station 1, so station 1 is ruled out, too.", [5, 1, 2, 3, 4], [4, 4, 1, 5, 1]),
        case("Not enough gas", "All together cost more than they give.", [2, 3, 4], [3, 4, 3]),
        case("One station", "Around the circle and back to itself.", [5], [5]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Candy
# ═════════════════════════════════════════════════════════════════════════════

def row_of_kids(ratings, candies, i=None, other=None, tones=None, **values):
    n = len(ratings)
    colours = {**({other: "a"} if other is not None else {}), **({i: "now"} if i is not None else {}), **(tones or {})}
    return board(grid("r", ratings, "the ratings", cols=range(n), tones=colours, look="bars"), grid("c", candies, "the candies", tones=colours), candies=sum(x or 0 for x in candies), **values)


def candy_start(e):
    v = e.a
    return "Every child gets one candy. That is the least anybody may have.", row_of_kids(v.ratings, v.candies)


def candy_pass(side):
    def frame(e):
        v, b = e.a, e.b
        if not hasattr(v, "i") or memory.get(side) == v.i:
            return MERGE
        memory[side] = v.i
        i, j = v.i, v.i + side
        mine, theirs = v.ratings[i], v.ratings[j]
        first = memory.setdefault("begun", set())
        head = ""
        if side not in first:
            first.add(side)
            head = "First from left to right, looking only at the left neighbour. " if side < 0 else "Now from right to left, looking only at the right neighbour. "
        where = "left" if side < 0 else "right"
        if v.candies == b.candies:
            if mine > theirs:
                said = f"Child {i} ({mine}) is rated higher than child {j} ({theirs}) and needs more than {v.candies[j]}. It already has {v.candies[i]}, so nothing changes."
            else:
                said = f"Child {i} ({mine}) is not rated higher than child {j} on its {where} ({theirs}). No demand from this side."
            return head + said, row_of_kids(v.ratings, v.candies, i, j)
        return (head + f"Child {i} ({mine}) is rated higher than child {j} on its {where} ({theirs}). So it needs one more than {v.candies[j]}: {v.candies[i]}.", row_of_kids(v.ratings, v.candies, i, j),
                ask(f"Child {i} is rated higher than child {j}, and child {j} has {v.candies[j]}. How many does child {i} need at least?", v.candies[i], (v.candies[j], "It must be MORE than the neighbour has."), (v.candies[i] + 1, "One more is enough.")))
    return frame


def candy_done(e):
    v = e.b
    n = len(v.ratings)
    return f"Both sides are satisfied. {' + '.join(map(str, v.candies))} = {e.result} candies." if n > 1 else "One child, one candy.", row_of_kids(v.ratings, v.candies, None, None, {k: "good" for k in range(n)}, answer=e.result)


HILL = [1, 3, 4, 2, 1]


def hill(candies, tones=None):
    return row_of_kids(HILL, candies, None, None, tones)


explain(
    "Candy", "board", "fewest_candies",
    plain="Children stand in a line. Each gets at least one candy, and whoever is rated higher than a direct neighbour gets more than that neighbour. How few candies are enough?",
    slow="Handing out more again and again until nobody complains: for 100,000 children in falling order, that takes billions of steps.",
    idea="Each child has two demands: one because of its left neighbour, one because of its right neighbour. Look at them separately. One walk from left to right takes care of all left neighbours, one walk back of all right neighbours. Each child gets the larger of its two demands.",
    recipe=dict(keep="The candies of each child.", start="One for everybody.", step="From left to right: rated higher than the left neighbour? Then one more than it has. The same from right to left.",
                why="Each number is only as large as a chain of demands forces it to be. So nobody can have less.", answer="The sum of all candies."),
    time="O(n)", space="O(n)", legend={"now": "this child", "a": "the neighbour compared", "good": "satisfied", "bad": "not satisfied"},
    why=intro("One side at a time.",
              ("Child 2 is rated highest. How many candies does it need? Left of it, the ratings rise: 1, 3, 4. Right of it, they fall: 4, 2, 1. Both sides demand something.", hill([1, 1, 1, 1, 1], {2: "now"})),
              ("Look only at the left neighbours. Then walking from left to right is enough: 1, 2, 3. Child 3 is satisfied from this side with 1. But it is rated higher than child 4!", hill([1, 2, 3, 1, 1], {3: "bad", 4: "bad"})),
              ("Now only the right neighbours, walking back: child 3 needs 2, child 2 needs 3 and has that already. Always take the larger of the two demands.", hill([1, 2, 3, 2, 1], {k: "good" for k in range(5)}),
               ask("A child needs 4 because of its left neighbour and 2 because of its right one. How many does it get?", 4, (6, "4 candies are more than both neighbours have."), (2, "Then the left side is not satisfied."))),
              label="The key insight"),
    notes={"cpp": "accumulate with 0LL adds in 64 bits: up to 5 billion candies.", "java": "The sum can reach 5 billion, so it is a long.", "python": "Two loops, one after the other. That is still O(n)."},
    blocks={
        "start": text("One for everybody", "The least that is allowed."),
        "left": text("Compare with the left neighbour", "From left to right, so the neighbour already has its final number for this side."),
        "right": text("Compare with the right neighbour", "From right to left. What the first walk gave stays, unless this side demands more.", None, "Without max, the second walk could take candies away that the left side needs."),
        "done": text("Add them up", "Everybody has the least that satisfies both sides."),
        "io": text("Read the input", "Reads the ratings."),
    },
    frames={"start": opening("candies")(candy_start), "left": candy_pass(-1), "right": candy_pass(1), "done": candy_done},
    cases=[
        case("Example", "The child in the middle is rated lowest.", [1, 0, 2]),
        case("Up and down", "The top has to satisfy both sides.", [1, 2, 5, 4, 3, 1]),
        case("Equal ratings", "Equal neighbours demand nothing from each other.", [1, 2, 2]),
        case("One child", "One candy is enough.", [7]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Partition Labels
# ═════════════════════════════════════════════════════════════════════════════

def cut_view(s, i, start, end, out, tones=None, arrow=None, **values):
    n = len(s)
    colours, at = {}, 0
    for length in out:
        for k in range(at, at + length):
            colours[k] = "good"
        at += length
    if end is not None:
        colours.update({k: "a" for k in range(start, end + 1)})
    if i is not None:
        colours[i] = "now"
    colours.update(tones or {})
    letters = memory["letters"]
    links = [(("s", i), ("s", arrow), "now")] if arrow is not None and arrow > i else []
    last = memory["last"]
    slots = memory["pieces"]
    return board(grid("s", list(s), "s", cols=range(n), tones=colours), grid("last", [[last.get(c) for c in letters]], "last: where each letter stands for the last time", cols=letters, heads=["place"]),
                 grid("out", [*out, *[None] * (slots - len(out))], "the lengths of the pieces"), links=links, **values)


def cut_last(e):
    if not isinstance(e.a.last if hasattr(e.a, "last") else None, dict):
        return MERGE
    s = e.a.s
    memory.clear()
    last = e.a.last
    count, end = 0, 0
    for k, c in enumerate(s):
        end = max(end, last[c])
        count += k == end
    memory.update(letters=sorted(set(s)), last=last, pieces=count)
    return "First note for each letter where it stands for the last time. A piece that contains a letter must reach at least that far.", cut_view(s, None, 0, None, [])


def cut_reach(e):
    v, b = e.a, e.b
    to = v.last[v.c]
    fresh = v.i == v.start
    if fresh:
        said = f"A new piece begins with {v.c}. Its last {v.c} stands at place {to}, so the piece must reach at least that far."
    elif v.end > b.end:
        said = f"{v.c} is in the piece now, and its last one stands at place {to}. The piece must grow from {b.end} to {v.end}."
    else:
        said = f"{v.c} is in the piece now. Its last one stands at place {to}, so {'right here' if to == v.i else 'within the piece'}. The end stays at {v.end}."
    return (said, cut_view(v.s, v.i, v.start, v.end, v.out, arrow=to),
            ask(f"The piece reaches up to place {b.end}. Now comes {v.c}, and its last one is at place {to}. Where does the piece end now?", v.end, (to if to != v.end else b.end, "The piece must contain every letter completely."), (v.i, "Then a letter would occur in two pieces.")) if not fresh and v.end != v.i else None)


def cut_cut(e):
    v, b = e.a, e.b
    if len(v.out) == len(b.out):
        return MERGE
    return f"Place {v.i} is the end of the piece: every letter in it stands for the last time in it. So cut here. The piece {v.s[b.start:v.i + 1]} has the length {v.out[-1]}.", cut_view(v.s, None, v.start, None, v.out)


def cut_done(e):
    return f"The whole text is cut into {plural(len(e.result), 'piece')}: {names(e.result)}.", cut_view(e.b.s, None, 0, None, e.result, answer=" ".join(map(str, e.result)))


def strip(tones, links=(), **values):
    return board(grid("s", list("abacdc"), "s", cols=range(6), tones=tones), links=[(("s", a), ("s", b), "now") for a, b in links], **values)


explain(
    "Partition Labels", "board", "pieces",
    plain="Cut a text into as many pieces as possible, so that no letter occurs in two of them.",
    slow="Trying every way to cut: a text with 100 letters already has 2^99 ways.",
    idea="A piece that contains a letter must contain ALL of its occurrences, so it must reach at least to the last one. Walk along, let the end of the piece grow where needed, and cut as soon as you arrive at the end.",
    recipe=dict(keep="The beginning and the end of the current piece.", start="For each letter, the place where it stands for the last time.", step="Move the end to the last place of this letter, if that is further. Are we at the end? Then cut.",
                why="The piece can never end earlier, because a letter in it comes again later. So cutting at the first possible place gives the most pieces.", answer="The lengths of the pieces."),
    time="O(n)", space="O(26)", legend={"now": "this letter", "a": "the current piece", "good": "finished pieces", "bad": "not allowed"},
    why=intro("A letter pulls the end along.",
              ("Can the first piece be just a? No: there is another a at place 2. It would lie in a different piece.", strip({0: "a", 2: "bad"})),
              ("So the first a forces the piece to reach place 2. On the way there is a b, but b does not occur later. So place 2 is enough: cut.", strip({0: "now", 1: "a", 2: "a"}, [(0, 2)])),
              ("The next piece begins with c. Its last one is at place 5, so everything up to there belongs together. Two pieces: 3 and 3.", strip({**{k: "good" for k in range(3)}, 3: "now", 4: "a", 5: "a"}, [(3, 5)]),
               ask("A piece would end at place 7. On the way comes an x, whose last one is at place 12. What now?", "the piece must reach 12", ("cut before the x", "Then letters from before might stand after the cut."), ("cut at 7 anyway", "Then x would be in two pieces."))),
              label="The key insight"),
    notes={"cpp": "Later places overwrite earlier ones, so the last one remains.", "java": "Later places overwrite earlier ones, so the last one remains.", "python": "In the dict, later places overwrite earlier ones, so the last one remains."},
    blocks={
        "last": text("Where does each letter end?", "One walk notes the last place of every letter."),
        "start": text("The first piece", "It begins at place 0."),
        "reach": text("Does the piece have to grow?", "It must contain the last occurrence of this letter."),
        "cut": text("Can we cut here?", "Yes, if we have arrived at the end of the piece."),
        "done": text("All pieces", "The last piece ends with the text."),
        "io": text("Read the input", "Reads the text."),
    },
    frames={"last": cut_last, "start": lambda e: MERGE, "reach": cut_reach, "cut": cut_cut, "done": cut_done},
    cases=[
        case("Example", "Three pieces.", "ababcacadefe"),
        case("One piece", "The first letter comes again at the very end.", "abca"),
        case("All different", "Every letter is a piece of its own.", "abc"),
    ])
