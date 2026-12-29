"""What the backtracking explanations share: the tree of all decisions, which appears step by step as the program walks it."""
from board import board, graph, grid, line_up
from graph_draw import memory

LEGEND = {"now": "we stand here", "a": "the choices that lead here", "good": "an answer", "out": "finished", "bad": "not allowed"}


def plan(kids, label, results, height=38, show_results=str):
    """kids(path): the paths one choice longer, in the order in which the program tries them. A path is a tuple of choices.
    results: how many answers there will be. Lays out the whole tree, so that nothing moves later."""
    memory.clear()
    order, edges, spots = [()], [], {}
    leaf = [0]

    def go(path, level):
        below = []
        for k in kids(path):
            edges.append((path, k))
            order.append(k)
            below.append(go(k, level + 1))
        if below:
            x = (below[0] + below[-1]) / 2
        else:
            x = leaf[0]
            leaf[0] += 1
        spots[path] = (x, level)
        return x

    go((), 0)
    wide, deep = max(1, leaf[0] - 1), max(1, max(y for _, y in spots.values()))
    index = {p: i for i, p in enumerate(order)}
    memory.update(index=index, nodes=[(spots[p][0] / wide if leaf[0] > 1 else .5, spots[p][1] / deep, label(p) if p else "start") for p in order],
                  edges=[(index[a], index[b], None) for a, b in edges], seen={()}, good=set(), bad=set(), out=[], size=max(1, results), height=40 + height * deep, name=show_results)


def visit(path, kind=None):
    memory["seen"].add(path)
    if kind:
        memory[kind].add(path)


def tree(here, now="now"):
    """The part of the tree that has been walked. here: the path to where the program is."""
    m = memory
    above = {here[:k] for k in range(len(here))}
    tones = {}
    for p, i in m["index"].items():
        tones[i] = ("hide" if p not in m["seen"] else now if p == here else "bad" if p in m["bad"] else "good" if p in m["good"] else "a" if p in above else "out")
    lines = {}
    for k, (a, b, _) in enumerate(m["edges"]):
        child = next(p for p, i in m["index"].items() if i == b) if "paths" not in m else m["paths"][b]
        lines[k] = "hide" if tones[b] == "hide" else "a" if child == here or child in above else None
    return graph(m["nodes"], m["edges"], tones, lines, height=m["height"])


def answers(fresh=False, title="the answers so far"):
    m = memory
    found = [m["name"](x) for x in m["out"]]
    return line_up("out", title, found, m["size"], {len(found) - 1: "good"} if fresh and found else {})


def scene(here, *grids, now="now", fresh=False, title="the answers so far", **values):
    return board(*grids, answers(fresh, title), graph=tree(here, now), **values)


def said(path, joint=" "):
    return joint.join(map(str, path)) if path else "nothing"
