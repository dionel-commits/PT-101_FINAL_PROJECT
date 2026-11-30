import tkinter as tk
from tkinter import ttk, messagebox


def schedule_fcfs(processes):
    """First Come First Served (non-preemptive)."""
    ordered = sorted(processes, key=lambda p: (p["arrival"], p["order"]))
    time = 0
    gantt = []
    results = {}

    for p in ordered:
        if time < p["arrival"]:
            gantt.append(("IDLE", time, p["arrival"]))
            time = p["arrival"]

        start = time
        time += p["burst"]
        gantt.append((p["pid"], start, time))
        results[p["pid"]] = {
            "completion": time,
            "turnaround": time - p["arrival"],
            "waiting": time - p["arrival"] - p["burst"],
        }

    return gantt, results


def schedule_sjf(processes):
    """Shortest Job First (non-preemptive)."""
    remaining = processes[:]
    time = 0
    gantt = []
    results = {}

    while remaining:
        available = [p for p in remaining if p["arrival"] <= time]
        if not available:
            next_arrival = min(p["arrival"] for p in remaining)
            gantt.append(("IDLE", time, next_arrival))
            time = next_arrival
            continue

        p = min(available, key=lambda x: (x["burst"], x["arrival"], x["order"]))
        remaining.remove(p)
        start = time
        time += p["burst"]
        gantt.append((p["pid"], start, time))
        results[p["pid"]] = {
            "completion": time,
            "turnaround": time - p["arrival"],
            "waiting": time - p["arrival"] - p["burst"],
        }

    return gantt, results


def schedule_srtf(processes):
    """Shortest Remaining Time First (preemptive), simulated one time unit at a time."""
    remaining = {p["pid"]: p["burst"] for p in processes}
    by_id = {p["pid"]: p for p in processes}
    completed = set()
    time = 0
    gantt = []
    results = {}

    while len(completed) < len(processes):
        available = [
            p for p in processes
            if p["arrival"] <= time and p["pid"] not in completed
            and remaining[p["pid"]] > 0
        ]

        if not available:
            next_arrival = min(
                p["arrival"] for p in processes if p["pid"] not in completed
                and p["arrival"] > time
            )
            gantt.append(("IDLE", time, next_arrival))
            time = next_arrival
            continue

        p = min(available, key=lambda x: (remaining[x["pid"]], x["arrival"], x["order"]))
        start = time
        remaining[p["pid"]] -= 1
        time += 1

        if gantt and gantt[-1][0] == p["pid"] and gantt[-1][2] == start:
            old = gantt[-1]
            gantt[-1] = (old[0], old[1], time)
        else:
            gantt.append((p["pid"], start, time))

        if remaining[p["pid"]] == 0:
            completed.add(p["pid"])
            turnaround = time - p["arrival"]
            results[p["pid"]] = {
                "completion": time,
                "turnaround": turnaround,
                "waiting": turnaround - p["burst"],
            }

    return gantt, results


def schedule_round_robin(processes, quantum):
    """Round Robin with arrivals added to the ready queue in arrival order."""
    ordered = sorted(processes, key=lambda p: (p["arrival"], p["order"]))
    remaining = {p["pid"]: p["burst"] for p in processes}
    time = 0
    index = 0
    ready = []
    gantt = []
    results = {}

    while len(results) < len(processes):
        while index < len(ordered) and ordered[index]["arrival"] <= time:
            ready.append(ordered[index])
            index += 1

        if not ready:
            next_arrival = ordered[index]["arrival"]
            if time < next_arrival:
                gantt.append(("IDLE", time, next_arrival))
                time = next_arrival
            continue

        p = ready.pop(0)
        run_time = min(quantum, remaining[p["pid"]])
        start = time
        time += run_time
        remaining[p["pid"]] -= run_time
        gantt.append((p["pid"], start, time))

        # Processes that arrived while this process was running join before it is requeued.
        while index < len(ordered) and ordered[index]["arrival"] <= time:
            ready.append(ordered[index])
            index += 1

        if remaining[p["pid"]] > 0:
            ready.append(p)
        else:
            turnaround = time - p["arrival"]
            results[p["pid"]] = {
                "completion": time,
                "turnaround": turnaround,
                "waiting": turnaround - p["burst"],
            }

    return gantt, results


def schedule_priority(processes):
    """Non-preemptive priority scheduling; smaller priority number = higher priority."""
    remaining = processes[:]
    time = 0
    gantt = []
    results = {}

    while remaining:
        available = [p for p in remaining if p["arrival"] <= time]
        if not available:
            next_arrival = min(p["arrival"] for p in remaining)
            gantt.append(("IDLE", time, next_arrival))
            time = next_arrival
            continue

        p = min(available, key=lambda x: (x["priority"], x["arrival"], x["order"]))
        remaining.remove(p)
        start = time
        time += p["burst"]
        gantt.append((p["pid"], start, time))
        turnaround = time - p["arrival"]
        results[p["pid"]] = {
            "completion": time,
            "turnaround": turnaround,
            "waiting": turnaround - p["burst"],
        }

    return gantt, results



class CPUSchedulingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("CPU Scheduling Simulator")
        self.root.geometry("1120x820")
        self.root.minsize(760, 600)
        self.processes = []
        self.next_order = 0
        self.setup_style()
        self.build_interface()

    def setup_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        self.root.configure(bg="#eef2f7")
        style.configure("App.TFrame", background="#eef2f7")
        style.configure("Card.TLabelframe", background="#ffffff", padding=12)
        style.configure("Card.TLabelframe.Label", font=("Segoe UI", 10, "bold"),
                        foreground="#243247", background="#ffffff")
        style.configure("Title.TLabel", font=("Segoe UI", 22, "bold"),
                        foreground="#172b4d", background="#eef2f7")
        style.configure("Sub.TLabel", font=("Segoe UI", 10),
                        foreground="#617087", background="#eef2f7")
        style.configure("Treeview", rowheight=29, font=("Segoe UI", 10),
                        background="#ffffff", fieldbackground="#ffffff")
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"),
                        background="#e5ebf3", foreground="#243247")
        style.map("Treeview", background=[("selected", "#cfe2ff")],
                  foreground=[("selected", "#172b4d")])
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"),
                        padding=(12, 7))
        style.configure("TButton", font=("Segoe UI", 9), padding=(9, 6))
        style.configure("TEntry", padding=6)
        style.configure("TCombobox", padding=5)

    def build_interface(self):
        # Scrollable page: mouse wheel and scrollbar both move the whole interface.
        outer = ttk.Frame(self.root, style="App.TFrame")
        outer.pack(fill="both", expand=True)
        self.page_canvas = tk.Canvas(outer, bg="#eef2f7", highlightthickness=0)
        page_scroll = ttk.Scrollbar(outer, orient="vertical", command=self.page_canvas.yview)
        self.page_canvas.configure(yscrollcommand=page_scroll.set)
        page_scroll.pack(side="right", fill="y")
        self.page_canvas.pack(side="left", fill="both", expand=True)

        main = ttk.Frame(self.page_canvas, style="App.TFrame", padding=18)
        self.page_window = self.page_canvas.create_window((0, 0), window=main, anchor="nw")
        main.bind("<Configure>", lambda _e: self.page_canvas.configure(
            scrollregion=self.page_canvas.bbox("all")))
        self.page_canvas.bind("<Configure>", lambda e: self.page_canvas.itemconfigure(
            self.page_window, width=e.width))
        self.page_canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        self.page_canvas.bind_all("<Button-4>", lambda _e: self.page_canvas.yview_scroll(-3, "units"))
        self.page_canvas.bind_all("<Button-5>", lambda _e: self.page_canvas.yview_scroll(3, "units"))

        ttk.Label(main, text="CPU Scheduling Simulator", style="Title.TLabel").pack(anchor="w")
        ttk.Label(main, text="Add processes, choose a scheduling algorithm, then run the simulation.",
                  style="Sub.TLabel").pack(anchor="w", pady=(3, 14))

        input_box = ttk.LabelFrame(main, text="1  |  Process Input", style="Card.TLabelframe")
        input_box.pack(fill="x", pady=(0, 10))
        fields = ttk.Frame(input_box)
        fields.pack(fill="x", pady=(0, 10))
        self.arrival_var = tk.StringVar(value="0")
        self.burst_var = tk.StringVar(value="5")
        self.priority_var = tk.StringVar(value="1")

        for col, (label, var, width) in enumerate([
            ("Arrival Time (AT)", self.arrival_var, 15),
            ("Burst Time (BT)", self.burst_var, 15),
        ]):
            cell = ttk.Frame(fields)
            cell.grid(row=0, column=col, padx=(0, 12), sticky="w")
            ttk.Label(cell, text=label).pack(anchor="w")
            ttk.Entry(cell, textvariable=var, width=width).pack(anchor="w", pady=(4, 0))

        buttons = ttk.Frame(fields)
        buttons.grid(row=0, column=3, padx=(4, 0), pady=(18, 0), sticky="w")
        ttk.Button(buttons, text="＋ Add Process", style="Accent.TButton",
                   command=self.add_process).pack(side="left", padx=(0, 6))
        ttk.Button(buttons, text="Remove Selected", command=self.remove_selected).pack(side="left")

        ttk.Label(input_box, text="Process list", font=("Segoe UI", 9, "bold")).pack(anchor="w")
        process_frame = ttk.Frame(input_box)
        process_frame.pack(fill="x", pady=(5, 0))
        self.process_table = ttk.Treeview(
            process_frame, columns=("pid", "arrival", "burst", "priority"),
            show="headings", height=5)
        for col, heading, width in [
            ("pid", "Process", 130), ("arrival", "AT", 150),
            ("burst", "BT", 150), ("priority", "Priority", 150)
        ]:
            self.process_table.heading(col, text=heading)
            self.process_table.column(col, width=width, anchor="center")
        process_y = ttk.Scrollbar(process_frame, orient="vertical", command=self.process_table.yview)
        process_x = ttk.Scrollbar(process_frame, orient="horizontal", command=self.process_table.xview)
        self.process_table.configure(yscrollcommand=process_y.set, xscrollcommand=process_x.set)
        self.process_table.grid(row=0, column=0, sticky="nsew")
        process_y.grid(row=0, column=1, sticky="ns")
        process_x.grid(row=1, column=0, sticky="ew")
        process_frame.columnconfigure(0, weight=1)

        settings = ttk.LabelFrame(main, text="2  |  Scheduling Settings", style="Card.TLabelframe")
        settings.pack(fill="x", pady=(0, 10))
        ttk.Label(settings, text="Algorithm:").grid(row=0, column=0, padx=(0, 7), pady=5, sticky="w")
        self.algorithm_var = tk.StringVar(value="First Come First Served (FCFS)")
        algorithms = [
            "First Come First Served (FCFS)", "Shortest Job First (SJF)",
            "Shortest Remaining Time First (SRTF)", "Round Robin (RR)",
            "Priority Scheduling"
        ]
        self.algorithm_box = ttk.Combobox(settings, textvariable=self.algorithm_var,
                                          values=algorithms, state="readonly", width=38)
        self.algorithm_box.grid(row=0, column=1, padx=5, pady=5, sticky="w")
        self.algorithm_box.bind("<<ComboboxSelected>>", self.update_quantum_state)
        ttk.Label(settings, text="Time Quantum (RR):").grid(row=0, column=2, padx=(18, 5), pady=5)
        self.quantum_var = tk.StringVar(value="2")
        self.quantum_entry = ttk.Entry(settings, textvariable=self.quantum_var, width=9)
        self.quantum_entry.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(settings, text="Priority (smaller = higher):").grid(
            row=0, column=4, padx=(18, 5), pady=5, sticky="w")
        self.priority_entry = ttk.Entry(settings, textvariable=self.priority_var, width=9)
        self.priority_entry.grid(row=0, column=5, padx=5, pady=5)

        actions = ttk.Frame(settings)
        actions.grid(row=1, column=0, columnspan=4, sticky="w", pady=(8, 0))
        ttk.Button(actions, text="▶ Run Scheduling", style="Accent.TButton",
                   command=self.run_scheduling).pack(side="left", padx=(0, 7))
        ttk.Button(actions, text="Clear All", command=self.clear_all).pack(side="left")

        result_box = ttk.LabelFrame(main, text="3  |  Simulation Results", style="Card.TLabelframe")
        result_box.pack(fill="both", expand=True, pady=(0, 10))
        self.summary_var = tk.StringVar(value="Add at least one process, then run the scheduler.")
        ttk.Label(result_box, textvariable=self.summary_var,
                  font=("Segoe UI", 10, "bold"), foreground="#245b8f",
                  background="#ffffff").pack(anchor="w", pady=(0, 10))

        gantt_frame = ttk.LabelFrame(result_box, text="Gantt Chart", padding=8)
        gantt_frame.pack(fill="x", pady=(0, 10))
        self.gantt_canvas = tk.Canvas(gantt_frame, height=112, bg="#fbfcfe",
                                     highlightthickness=1, highlightbackground="#dce3ed")
        self.gantt_canvas.pack(fill="x", expand=True)

        ttk.Label(result_box, text="Per-process results", font=("Segoe UI", 10, "bold"),
                  background="#ffffff", foreground="#243247").pack(anchor="w", pady=(0, 5))
        result_frame = ttk.Frame(result_box)
        result_frame.pack(fill="x")
        columns = ("pid", "arrival", "burst", "completion", "turnaround", "waiting", "response")
        self.result_table = ttk.Treeview(result_frame, columns=columns, show="headings", height=7)
        headings = [
            ("pid", "Process", 105), ("arrival", "AT", 85), ("burst", "BT", 85),
            ("completion", "CT", 85), ("turnaround", "TAT", 95),
            ("waiting", "WT", 85), ("response", "RT", 85)
        ]
        for col, heading, width in headings:
            self.result_table.heading(col, text=heading)
            self.result_table.column(col, width=width, anchor="center")
        result_y = ttk.Scrollbar(result_frame, orient="vertical", command=self.result_table.yview)
        result_x = ttk.Scrollbar(result_frame, orient="horizontal", command=self.result_table.xview)
        self.result_table.configure(yscrollcommand=result_y.set, xscrollcommand=result_x.set)
        self.result_table.grid(row=0, column=0, sticky="nsew")
        result_y.grid(row=0, column=1, sticky="ns")
        result_x.grid(row=1, column=0, sticky="ew")
        result_frame.columnconfigure(0, weight=1)

        ttk.Label(result_box, text="Averages", font=("Segoe UI", 10, "bold"),
                  background="#ffffff", foreground="#243247").pack(anchor="w", pady=(12, 5))
        average_frame = ttk.Frame(result_box)
        average_frame.pack(fill="x")
        self.average_table = ttk.Treeview(
            average_frame, columns=("avg_tat", "avg_wt", "avg_rt"),
            show="headings", height=1)
        for col, heading in [
            ("avg_tat", "Average TAT"), ("avg_wt", "Average WT"), ("avg_rt", "Average RT")
        ]:
            self.average_table.heading(col, text=heading)
            self.average_table.column(col, anchor="center", width=180)
        self.average_table.pack(fill="x")

        ttk.Label(main, text="AT = Arrival Time  •  BT = Burst Time  •  CT = Completion Time  •  "
                  "TAT = Turnaround Time  •  WT = Waiting Time  •  RT = Response Time",
                  style="Sub.TLabel", wraplength=1000).pack(anchor="w", pady=(2, 8))
        self.update_quantum_state()

    def _on_mousewheel(self, event):
        if event.delta:
            self.page_canvas.yview_scroll(int(-event.delta / 120), "units")

    def update_quantum_state(self, event=None):
        algorithm = self.algorithm_var.get()

        # Time quantum is only relevant to Round Robin.
        if algorithm == "Round Robin (RR)":
            self.quantum_entry.state(["!disabled"])
        else:
            self.quantum_entry.state(["disabled"])

        # Priority is only relevant to Priority Scheduling.
        if algorithm == "Priority Scheduling":
            self.priority_entry.state(["!disabled"])
        else:
            self.priority_entry.state(["disabled"])

    def add_process(self):
        # Give AT and BT their own clear validation messages.
        try:
            arrival_text = self.arrival_var.get().strip()
            arrival = int(arrival_text)
        except (ValueError, TypeError):
            messagebox.showerror("Invalid Arrival Time (AT)",
                                 "Arrival Time (AT) must be a whole number. Please enter a number.")
            return
        try:
            burst_text = self.burst_var.get().strip()
            burst = int(burst_text)
        except (ValueError, TypeError):
            messagebox.showerror("Invalid Burst Time (BT)",
                                 "Burst Time (BT) must be a whole number. Please enter a number.")
            return
        priority = 1
        if self.algorithm_var.get() == "Priority Scheduling":
            try:
                priority_text = self.priority_var.get().strip()
                priority = int(priority_text)
            except (ValueError, TypeError):
                messagebox.showerror("Invalid Priority",
                                     "Priority must be a whole number. Please enter a number.")
                return

        if arrival < 0:
            messagebox.showerror("Invalid Arrival Time (AT)", "Arrival Time (AT) cannot be negative.")
            return
        if burst <= 0:
            messagebox.showerror("Invalid Burst Time (BT)", "Burst Time (BT) must be greater than zero.")
            return

        used_ids = {p["pid"] for p in self.processes}
        number = 1
        while f"P{number}" in used_ids:
            number += 1
        pid = f"P{number}"
        process = {"pid": pid, "arrival": arrival, "burst": burst,
                   "priority": priority, "order": self.next_order}
        self.next_order += 1
        self.processes.append(process)
        self.process_table.insert("", "end", iid=pid, values=(pid, arrival, burst, priority))
        self.clear_results()

    def remove_selected(self):
        selected = self.process_table.selection()
        if not selected:
            messagebox.showinfo("Remove Process", "Select a process to remove.")
            return
        selected_ids = set(selected)
        self.processes = [p for p in self.processes if p["pid"] not in selected_ids]
        for pid in selected:
            self.process_table.delete(pid)
        self.clear_results()

    def clear_results(self):
        for table in (self.result_table, self.average_table):
            for item in table.get_children():
                table.delete(item)
        self.gantt_canvas.delete("all")
        self.summary_var.set("Ready to calculate.")

    def clear_all(self):
        self.processes.clear()
        self.next_order = 0
        for item in self.process_table.get_children():
            self.process_table.delete(item)
        self.arrival_var.set("0")
        self.burst_var.set("5")
        self.priority_var.set("1")
        self.quantum_var.set("2")
        self.clear_results()

    def run_scheduling(self):
        if not self.processes:
            messagebox.showwarning("No Processes", "Please add at least one process first.")
            return
        algorithm = self.algorithm_var.get()
        if algorithm == "Round Robin (RR)":
            try:
                quantum = int(self.quantum_var.get().strip())
                if quantum <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Invalid Time Quantum",
                                     "Time Quantum must be a whole number greater than zero.")
                return
            gantt, results = schedule_round_robin(self.processes, quantum)
        elif algorithm == "First Come First Served (FCFS)":
            gantt, results = schedule_fcfs(self.processes)
        elif algorithm == "Shortest Job First (SJF)":
            gantt, results = schedule_sjf(self.processes)
        elif algorithm == "Shortest Remaining Time First (SRTF)":
            gantt, results = schedule_srtf(self.processes)
        else:
            gantt, results = schedule_priority(self.processes)
        self.show_results(gantt, results)

    def show_results(self, gantt, results):
        self.clear_results()
        total_tat = total_wt = total_rt = 0
        first_start = {}
        for pid, start, end in gantt:
            if pid != "IDLE" and pid not in first_start:
                first_start[pid] = start

        for p in sorted(self.processes, key=lambda x: x["order"]):
            r = results[p["pid"]]
            response = first_start[p["pid"]] - p["arrival"]
            total_tat += r["turnaround"]
            total_wt += r["waiting"]
            total_rt += response
            self.result_table.insert("", "end", values=(
                p["pid"], p["arrival"], p["burst"], r["completion"],
                r["turnaround"], r["waiting"], response
            ))

        count = len(self.processes)
        avg_tat = total_tat / count
        avg_wt = total_wt / count
        avg_rt = total_rt / count
        self.average_table.insert("", "end", values=(
            f"{avg_tat:.2f}", f"{avg_wt:.2f}", f"{avg_rt:.2f}"
        ))
        self.summary_var.set(
            f"Completed {count} process(es)  •  Average TAT: {avg_tat:.2f}  •  "
            f"Average WT: {avg_wt:.2f}  •  Average RT: {avg_rt:.2f}"
        )
        self.draw_gantt(gantt)

    def draw_gantt(self, gantt):
        self.gantt_canvas.delete("all")
        if not gantt:
            return
        canvas_width = max(self.gantt_canvas.winfo_width(), 650)
        left, right = 28, 28
        total_time = max(end for _, _, end in gantt)
        if total_time <= 0:
            return
        scale = (canvas_width - left - right) / total_time
        y1, y2 = 25, 67
        colors = ["#d9eaff", "#dff3e4", "#ffebd6", "#eee3fa", "#f9e1e8", "#e5edf2"]
        for i, (pid, start, end) in enumerate(gantt):
            x1, x2 = left + start * scale, left + end * scale
            fill = "#e9edf2" if pid == "IDLE" else colors[(int(pid[1:]) - 1) % len(colors)]
            self.gantt_canvas.create_rectangle(x1, y1, x2, y2, fill=fill, outline="#718096")
            if x2 - x1 > 25:
                self.gantt_canvas.create_text((x1 + x2) / 2, (y1 + y2) / 2,
                                              text=pid, font=("Segoe UI", 9, "bold"))
            self.gantt_canvas.create_text(x1, 78, text=str(start), anchor="n",
                                          font=("Segoe UI", 8), fill="#526176")
        self.gantt_canvas.create_text(left + total_time * scale, 78, text=str(total_time),
                                      anchor="n", font=("Segoe UI", 8), fill="#526176")


if __name__ == "__main__":
    root = tk.Tk()
    app = CPUSchedulingApp(root)
    root.mainloop()
