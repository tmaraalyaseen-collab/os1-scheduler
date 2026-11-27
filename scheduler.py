import sys


def read_processes(path):
    """Read processes from file. Skips comments (#), blank lines and the 'q' line."""
    procs = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            if parts[0] == "q":
                continue
            name, arrival, burst, priority = parts[0], int(parts[1]), int(parts[2]), int(parts[3])
            procs.append({"name": name, "arrival": arrival, "burst": burst, "priority": priority})
    return procs


def pnum(p):
    """Number inside the name (P2 -> 2), used as the last tie-breaker."""
    return int("".join(c for c in p["name"] if c.isdigit()))


def fcfs(procs):
    order = sorted(procs, key=lambda p: (p["arrival"], pnum(p)))
    time, gantt, results = 0, [], {}
    for p in order:
        if time < p["arrival"]:                      # CPU idle
            gantt.append(("idle", time, p["arrival"]))
            time = p["arrival"]
        start, time = time, time + p["burst"]
        gantt.append((p["name"], start, time))
        results[p["name"]] = {"start": start, "finish": time}
    return gantt, finish_metrics(procs, results)


def priority_np(procs):
    """Non-preemptive priority: smaller number = more important."""
    remaining = list(procs)
    time, gantt, results = 0, [], {}
    while remaining:
        ready = [p for p in remaining if p["arrival"] <= time]
        if not ready:                                 # CPU idle until next arrival
            nxt = min(p["arrival"] for p in remaining)
            gantt.append(("idle", time, nxt))
            time = nxt
            continue
        # tie-break: priority, then earlier arrival, then smaller process number
        p = min(ready, key=lambda p: (p["priority"], p["arrival"], pnum(p)))
        start, time = time, time + p["burst"]
        gantt.append((p["name"], start, time))
        results[p["name"]] = {"start": start, "finish": time}
        remaining.remove(p)
    return gantt, finish_metrics(procs, results)


def finish_metrics(procs, results):
    table = []
    for p in procs:
        r = results[p["name"]]
        turnaround = r["finish"] - p["arrival"]
        table.append({
            "name": p["name"],
            "finish": r["finish"],
            "turnaround": turnaround,
            "waiting": turnaround - p["burst"],
            "response": r["start"] - p["arrival"],
        })
    return table


def averages(table):
    n = len(table)
    return {k: sum(r[k] for r in table) / n for k in ("waiting", "turnaround", "response")}


def show(title, gantt, table):
    print(f"=== {title} ===")
    print("Gantt: " + " ".join(f"| {n} {s}-{e}" for n, s, e in gantt) + " |")
    print(f"{'Proc':<6}{'Finish':<8}{'Turnaround':<12}{'Waiting':<9}{'Response'}")
    for r in table:
        print(f"{r['name']:<6}{r['finish']:<8}{r['turnaround']:<12}{r['waiting']:<9}{r['response']}")
    a = averages(table)
    print(f"Average: waiting = {a['waiting']:.2f}  turnaround = {a['turnaround']:.2f}  response = {a['response']:.2f}\n")
    return a


def compare(name1, a1, name2, a2):
    print("=== Comparison ===")
    for key in ("waiting", "turnaround", "response"):
        x, y = a1[key], a2[key]
        if x < y:
            res = f"{name1} is better ({x:.2f} vs {y:.2f})"
        elif y < x:
            res = f"{name2} is better ({y:.2f} vs {x:.2f})"
        else:
            res = f"Equal ({x:.2f})"
        print(f"{key.capitalize() + ':':<12}{res}")


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    procs = read_processes(path)
    g1, t1 = fcfs(procs)
    a1 = show("FCFS", g1, t1)
    g2, t2 = priority_np(procs)
    a2 = show("Priority (non-preemptive)", g2, t2)
    compare("FCFS", a1, "Priority", a2)


if __name__ == "__main__":
    main()
