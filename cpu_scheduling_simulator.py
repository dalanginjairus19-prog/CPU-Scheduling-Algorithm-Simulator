from collections import deque

# ==========================================
# CPU SCHEDULING SIMULATOR
# FCFS, SJF, SRTF, ROUND ROBIN
# ==========================================



def add_segment(gantt, pid, start, end, merge=True):
    if merge and gantt and gantt[-1][0] == pid and gantt[-1][2] == start:
        gantt[-1] = (pid, gantt[-1][1], end)
    else:
        gantt.append((pid, start, end))


def calculate_metrics(processes, completion, first_start):
    results = []

    for p in processes:
        pid = p["pid"]
        at = p["at"]
        bt = p["bt"]

        ct = completion[pid]
        tat = ct - at
        wt = tat - bt
        rt = first_start[pid] - at

        results.append({
            "pid": pid,
            "at": at,
            "bt": bt,
            "ct": ct,
            "tat": tat,
            "wt": wt,
            "rt": rt
        })

    return results


def display_results(name, gantt, results):
    print("\n" + "=" * 65)
    print(name)
    print("=" * 65)

    print("\nGANTT CHART:")
    for pid, start, end in gantt:
        print(f"| {pid} ", end="")
    print("|")

    print(gantt[0][1], end="")
    for pid, start, end in gantt:
        print(f"    {end}", end="")
    print()

    print("\nPROCESS DETAILS:")
    print(f"{'PID':<10}{'AT':<8}{'BT':<8}{'CT':<8}"
          f"{'TAT':<8}{'WT':<8}{'RT':<8}")

    for r in results:
        print(f"{r['pid']:<10}{r['at']:<8}{r['bt']:<8}"
              f"{r['ct']:<8}{r['tat']:<8}"
              f"{r['wt']:<8}{r['rt']:<8}")

    n = len(results)

    avg_tat = sum(r["tat"] for r in results) / n
    avg_wt = sum(r["wt"] for r in results) / n
    avg_rt = sum(r["rt"] for r in results) / n

    print("\nAVERAGE METRICS:")
    print(f"Average Turnaround Time: {avg_tat:.2f}")
    print(f"Average Waiting Time:    {avg_wt:.2f}")
    print(f"Average Response Time:   {avg_rt:.2f}")

    return avg_tat, avg_wt, avg_rt


# ==========================================
# 1. FIRST COME FIRST SERVED (FCFS)
# ==========================================

def fcfs(processes):
    gantt = []
    completion = {}
    first_start = {}
    time = 0

    ordered = sorted(processes, key=lambda p: (p["at"], p["order"]))

    for p in ordered:
        if time < p["at"]:
            add_segment(gantt, "IDLE", time, p["at"])
            time = p["at"]

        first_start[p["pid"]] = time

        start = time
        time += p["bt"]

        add_segment(gantt, p["pid"], start, time)
        completion[p["pid"]] = time

    return calculate_metrics(processes, completion, first_start), gantt


# ==========================================
# 2. SHORTEST JOB FIRST (NON-PREEMPTIVE)
# ==========================================

def sjf(processes):
    gantt = []
    completion = {}
    first_start = {}

    remaining = processes.copy()
    time = 0

    while remaining:
        available = [
            p for p in remaining if p["at"] <= time
        ]

        if not available:
            next_time = min(p["at"] for p in remaining)
            add_segment(gantt, "IDLE", time, next_time)
            time = next_time
            continue

        current = min(
            available,
            key=lambda p: (p["bt"], p["at"], p["order"])
        )

        pid = current["pid"]
        first_start[pid] = time

        start = time
        time += current["bt"]

        add_segment(gantt, pid, start, time)
        completion[pid] = time

        remaining.remove(current)

    return calculate_metrics(processes, completion, first_start), gantt


# ==========================================
# 3. SHORTEST REMAINING TIME FIRST (SRTF)
# PREEMPTIVE SJF
# ==========================================

def srtf(processes):
    gantt = []
    completion = {}
    first_start = {}

    remaining = {
        p["pid"]: p["bt"] for p in processes
    }

    lookup = {p["pid"]: p for p in processes}

    time = 0
    finished = 0
    n = len(processes)

    while finished < n:

        available = [
            p for p in processes
            if p["at"] <= time and remaining[p["pid"]] > 0
        ]

        if not available:
            add_segment(gantt, "IDLE", time, time + 1)
            time += 1
            continue

        current = min(
            available,
            key=lambda p: (
                remaining[p["pid"]],
                p["at"],
                p["order"]
            )
        )

        pid = current["pid"]

        if pid not in first_start:
            first_start[pid] = time

        add_segment(gantt, pid, time, time + 1)

        remaining[pid] -= 1
        time += 1

        if remaining[pid] == 0:
            completion[pid] = time
            finished += 1

    return calculate_metrics(processes, completion, first_start), gantt


# ==========================================
# 4. ROUND ROBIN (RR)
# ==========================================

def round_robin(processes, quantum):
    gantt = []
    completion = {}
    first_start = {}

    remaining = {
        p["pid"]: p["bt"] for p in processes
    }

    ordered = sorted(processes, key=lambda p: (p["at"], p["order"]))

    ready_queue = deque()
    time = 0
    index = 0

    print("\nROUND ROBIN EXECUTION DETAILS:")

    while index < len(ordered) or ready_queue:

        # Add arrived processes
        while index < len(ordered) and ordered[index]["at"] <= time:
            ready_queue.append(ordered[index])
            index += 1

        # Handle CPU idle time
        if not ready_queue:
            next_time = ordered[index]["at"]
            add_segment(gantt, "IDLE", time, next_time)
            time = next_time
            continue

        current = ready_queue.popleft()
        pid = current["pid"]

        if pid not in first_start:
            first_start[pid] = time

        start = time

        execution = min(quantum, remaining[pid])

        time += execution
        remaining[pid] -= execution

        # Keep individual quantum segments visible
        add_segment(gantt, pid, start, time, merge=False)

        print(
            f"{pid}: {start} - {time} | "
            f"Remaining Burst Time: {remaining[pid]}"
        )

        # Add newly arrived processes
        while index < len(ordered) and ordered[index]["at"] <= time:
            ready_queue.append(ordered[index])
            index += 1

        if remaining[pid] > 0:
            ready_queue.append(current)
        else:
            completion[pid] = time

    return calculate_metrics(processes, completion, first_start), gantt


# ==========================================
# MAIN PROGRAM
# ==========================================

print("=" * 55)
print("       CPU SCHEDULING ALGORITHM SIMULATOR")
print("=" * 55)

n = int(input("\nEnter number of processes: "))

if n <= 0:
    raise ValueError("Number of processes must be positive.")

processes = []
used_ids = set()

for i in range(n):
    print(f"\nProcess {i + 1}")

    pid = input("Process ID: ").strip()

    if not pid or pid in used_ids:
        raise ValueError("Process IDs must be unique and nonempty.")

    used_ids.add(pid)

    at = int(input("Arrival Time: "))
    bt = int(input("Burst Time: "))

    if at < 0 or bt <= 0:
        raise ValueError("Arrival time must be nonnegative and burst time positive.")

    processes.append({
        "pid": pid,
        "at": at,
        "bt": bt,
        "order": i
    })

quantum = int(input("\nEnter Round Robin Time Quantum: "))

if quantum <= 0:
    raise ValueError("Time quantum must be positive.")


# ==========================================
# RUN ALL ALGORITHMS
# ==========================================

comparison = {}

# FCFS
fcfs_results, fcfs_gantt = fcfs(processes)
comparison["FCFS"] = display_results(
    "FIRST COME FIRST SERVED (FCFS)",
    fcfs_gantt,
    fcfs_results
)

# SJF
sjf_results, sjf_gantt = sjf(processes)
comparison["SJF"] = display_results(
    "SHORTEST JOB FIRST (SJF)",
    sjf_gantt,
    sjf_results
)

# SRTF
srtf_results, srtf_gantt = srtf(processes)
comparison["SRTF"] = display_results(
    "SHORTEST REMAINING TIME FIRST (SRTF)",
    srtf_gantt,
    srtf_results
)

# Round Robin
rr_results, rr_gantt = round_robin(processes, quantum)
comparison["RR"] = display_results(
    "ROUND ROBIN (RR)",
    rr_gantt,
    rr_results
)


# ==========================================
# ALGORITHM COMPARISON
# ==========================================

print("\n" + "=" * 65)
print("              ALGORITHM COMPARISON")
print("=" * 65)

print(f"\n{'Algorithm':<15}{'Avg TAT':<15}{'Avg WT':<15}{'Avg RT':<15}")

for name, values in comparison.items():
    print(
        f"{name:<15}{values[0]:<15.2f}"
        f"{values[1]:<15.2f}{values[2]:<15.2f}"
    )

print("\nRound Robin Time Quantum:", quantum)

print("\nSIMULATION COMPLETED!")
