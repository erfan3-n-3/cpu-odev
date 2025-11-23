import csv
import threading
from copy import deepcopy

CTX_TIME = 0.001
PRIORITY_MAP = {"high": 0, "normal": 1, "low": 2}


# ------------------------------
#   CSV READER
# ------------------------------
def read_processes(path):
    procs = []
    with open(path, newline="") as f:
        r = csv.DictReader(f)
        for row in r:
            procs.append({
                "pid": row["Process_ID"],
                "arrival": int(row["Arrival_Time"]),
                "burst": int(row["CPU_Burst_Time"]),
                "remaining": int(row["CPU_Burst_Time"]),
                "priority": row["Priority"].lower().strip()
            })
    return procs


# ------------------------------
#   OUTPUT WRITER
# ------------------------------
def write_output(name, timeline, waiting, turnaround, ctx_count):
    busy = sum((end - start) for start, end, pid in timeline if pid != "IDLE")
    total_time = timeline[-1][1]
    efficiency = busy / (total_time + ctx_count * CTX_TIME)

    wt_vals = list(waiting.values())
    tt_vals = list(turnaround.values())

    with open(name, "w") as f:
        f.write("=== Timeline ===\n")
        for s, e, pid in timeline:
            f.write(f"[{s}] - {pid} - [{e}]\n")

        f.write("\nMAX Waiting Time: {}\n".format(max(wt_vals)))
        f.write("AVG Waiting Time: {:.4f}\n".format(sum(wt_vals)/len(wt_vals)))

        f.write("\nMAX Turnaround Time: {}\n".format(max(tt_vals)))
        f.write("AVG Turnaround Time: {:.4f}\n".format(sum(tt_vals)/len(tt_vals)))

        f.write("\n--- Throughput ---\n")
        for T in [50, 100, 150, 200]:
            f.write(f"T={T}: {sum(1 for x in tt_vals if x <= T)}\n")

        f.write("\nCPU Efficiency: {:.4f}%\n".format(efficiency*100))
        f.write("Context Switches: {}\n".format(ctx_count))


# ------------------------------
#   FCFS
# ------------------------------
def fcfs(procs):
    t = 0
    timeline = []
    waiting = {}
    turnaround = {}
    ctx = 0
    last = None

    procs = sorted(procs, key=lambda p: (p["arrival"], p["pid"]))

    for p in procs:
        if t < p["arrival"]:
            timeline.append((t, p["arrival"], "IDLE"))
            t = p["arrival"]

        if last and last != p["pid"]:
            ctx += 1
            t += CTX_TIME

        start = t
        t += p["burst"]
        timeline.append((start, t, p["pid"]))

        waiting[p["pid"]] = start - p["arrival"]
        turnaround[p["pid"]] = t - p["arrival"]
        last = p["pid"]

    return timeline, waiting, turnaround, ctx


# ------------------------------
#   Non-preemptive SJF
# ------------------------------
def sjf_nonpreemptive(procs):
    procs = deepcopy(procs)
    t = 0
    timeline = []
    waiting = {}
    turnaround = {}
    ctx = 0
    last = None
    remaining = {p["pid"]: p for p in procs}
    arrived = []

    while remaining:
        for p in procs:
            if p["arrival"] <= t and p["pid"] not in arrived and p["pid"] in remaining:
                arrived.append(p["pid"])

        if not arrived:
            next_arr = min(remaining[p]["arrival"] for p in remaining)
            timeline.append((t, next_arr, "IDLE"))
            t = next_arr
            continue

        ready = sorted([remaining[x] for x in arrived], key=lambda p: (p["burst"], p["arrival"]))
        p = ready[0]

        if last and last != p["pid"]:
            ctx += 1
            t += CTX_TIME

        start = t
        t += p["burst"]
        timeline.append((start, t, p["pid"]))

        waiting[p["pid"]] = start - p["arrival"]
        turnaround[p["pid"]] = t - p["arrival"]

        last = p["pid"]
        arrived.remove(p["pid"])
        del remaining[p["pid"]]

    return timeline, waiting, turnaround, ctx


# ------------------------------
#   Preemptive SJF (SRTF)
# ------------------------------
def srtf(procs):
    procs = deepcopy(procs)
    t = 0
    timeline = []
    waiting = {}
    turnaround = {}
    ctx = 0
    last = None
    remaining = {p["pid"]: p["burst"] for p in procs}
    completed = set()
    allp = {p["pid"]: p for p in procs}

    while len(completed) < len(procs):
        ready = [x for x in procs if x["arrival"] <= t and x["pid"] not in completed]

        if not ready:
            next_arr = min(p["arrival"] for p in procs if p["pid"] not in completed)
            timeline.append((t, next_arr, "IDLE"))
            t = next_arr
            continue

        cur = min(ready, key=lambda x: remaining[x["pid"]])
        pid = cur["pid"]

        if last and last != pid:
            ctx += 1
            t += CTX_TIME

        start = t
        t += 1
        remaining[pid] -= 1

        timeline.append((start, t, pid))

        if remaining[pid] == 0:
            completed.add(pid)
            turnaround[pid] = t - cur["arrival"]
            waiting[pid] = turnaround[pid] - cur["burst"]

        last = pid

    return timeline, waiting, turnaround, ctx


# ------------------------------
#   Round Robin
# ------------------------------
def round_robin(procs, quantum=4):
    procs = deepcopy(procs)
    t = 0
    timeline = []
    waiting = {}
    turnaround = {}
    ctx = 0
    last = None

    q = []
    remaining = {p["pid"]: p["burst"] for p in procs}
    arrived = set()

    while len(turnaround) < len(procs):
        for p in procs:
            if p["arrival"] <= t and p["pid"] not in arrived:
                q.append(p["pid"])
                arrived.add(p["pid"])

        if not q:
            next_arr = min(p["arrival"] for p in procs if p["pid"] not in arrived)
            timeline.append((t, next_arr, "IDLE"))
            t = next_arr
            continue

        pid = q.pop(0)

        if last and last != pid:
            ctx += 1
            t += CTX_TIME

        run = min(quantum, remaining[pid])
        start = t
        t += run
        remaining[pid] -= run
        timeline.append((start, t, pid))

        for p in procs:
            if start < p["arrival"] <= t and p["pid"] not in arrived:
                q.append(p["pid"])
                arrived.add(p["pid"])

        if remaining[pid] == 0:
            pinfo = next(p for p in procs if p["pid"] == pid)
            turnaround[pid] = t - pinfo["arrival"]
            waiting[pid] = turnaround[pid] - pinfo["burst"]
        else:
            q.append(pid)

        last = pid

    return timeline, waiting, turnaround, ctx


# ------------------------------
#   Non-preemptive Priority
# ------------------------------
def priority_nonpreemptive(procs):
    procs = deepcopy(procs)
    t = 0
    timeline = []
    waiting = {}
    turnaround = {}
    ctx = 0
    last = None
    remaining = {p["pid"]: p for p in procs}
    arrived = []

    while remaining:
        for p in procs:
            if p["arrival"] <= t and p["pid"] not in arrived and p["pid"] in remaining:
                arrived.append(p["pid"])

        if not arrived:
            next_arr = min(remaining[p]["arrival"] for p in remaining)
            timeline.append((t, next_arr, "IDLE"))
            t = next_arr
            continue

        ready = sorted([remaining[x] for x in arrived],
                       key=lambda p: (PRIORITY_MAP[p["priority"]], p["arrival"]))

        p = ready[0]

        if last and last != p["pid"]:
            ctx += 1
            t += CTX_TIME

        start = t
        t += p["burst"]
        timeline.append((start, t, p["pid"]))

        waiting[p["pid"]] = start - p["arrival"]
        turnaround[p["pid"]] = t - p["arrival"]

        last = p["pid"]
        arrived.remove(p["pid"])
        del remaining[p["pid"]]

    return timeline, waiting, turnaround, ctx


# ------------------------------
#   Preemptive Priority
# ------------------------------
def priority_preemptive(procs):
    procs = deepcopy(procs)
    t = 0
    timeline = []
    waiting = {}
    turnaround = {}
    ctx = 0
    last = None
    remaining = {p["pid"]: p["burst"] for p in procs}
    completed = set()
    allp = {p["pid"]: p for p in procs}

    while len(completed) < len(procs):
        ready = [x for x in procs if x["arrival"] <= t and x["pid"] not in completed]

        if not ready:
            next_arr = min(p["arrival"] for p in procs if p["pid"] not in completed)
            timeline.append((t, next_arr, "IDLE"))
            t = next_arr
            continue

        cur = min(ready,
                  key=lambda p: (PRIORITY_MAP[p["priority"]],
                                 remaining[p["pid"]]))

        pid = cur["pid"]

        if last and last != pid:
            ctx += 1
            t += CTX_TIME

        start = t
        t += 1
        remaining[pid] -= 1
        timeline.append((start, t, pid))

        if remaining[pid] == 0:
            completed.add(pid)
            turnaround[pid] = t - cur["arrival"]
            waiting[pid] = turnaround[pid] - cur["burst"]

        last = pid

    return timeline, waiting, turnaround, ctx


# ------------------------------
#   THREAD RUNNER
# ------------------------------
def run_case(csv_path, case_name):
    procs = read_processes(csv_path)

    algos = [
        ("fcfs", fcfs),
        ("srtf", srtf),
        ("sjf_nonpreemptive", sjf_nonpreemptive),
        ("round_robin", round_robin),
        ("priority_preemptive", priority_preemptive),
        ("priority_nonpreemptive", priority_nonpreemptive),
    ]

    for name, func in algos:
        outname = f"{name}_{case_name}.txt"

        if name == "round_robin":
            timeline, waiting, turnaround, ctx = func(deepcopy(procs), 4)
        else:
            timeline, waiting, turnaround, ctx = func(deepcopy(procs))

        write_output(outname, timeline, waiting, turnaround, ctx)


# ------------------------------
#   MAIN THREAD EXECUTION
# ------------------------------
t1 = threading.Thread(target=run_case, args=("case1.csv", "case1"))
t2 = threading.Thread(target=run_case, args=("case2.csv", "case2"))

t1.start()
t2.start()

t1.join()
t2.join()

print("DONE — Output files created.")
