
"""Tkinter GUI for COASTAL BANK Banking Management System."""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
import queue

from banking_system import (
    Result,
    SimulatedDispenser,
    AtmCustomer,
    OnlineCustomer,
    new_bank,
    single_account_bank,
    Bank
)


class BankingGUI:

    def __init__(self, root):

        self.root = root
        root.title("COASTAL BANK - Banking Management System")
        root.geometry("1120x950")
        root.minsize(980, 850)

        self.safe_mode = True
        self.bank = new_bank(True, 0)
        self.dispenser = SimulatedDispenser()

        self.atm_slots = threading.Semaphore(3)
        self.in_flight = 0
        self.sim_running = False
        self.demo_running = False

        self.sim_threads = []
        self.sim_customers = []
        self.sim_baseline = 0
        self.sim_total_ops = 0
        self.sim_stopped = False

        self.log_queue = queue.Queue()
        self.sim_gen = 0

        self._build()
        self.refresh()

        self.log(
            "[INFO] COASTAL BANK opened with 6 accounts "
            "of Rs. 10,000 each. Mode: SAFE. "
            "PIN of account n = 1000 + n."
        )

        self.root.after(150, self._tick)

    # ==========================================
    # MAIN GUI
    # ==========================================

    def _build(self):

        style = ttk.Style()

        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Title.TLabel",
            font=("Segoe UI", 15, "bold")
        )

        style.configure(
            "Bold.TLabel",
            font=("Segoe UI", 11, "bold")
        )

        heading = tk.Label(
            self.root,
            text="COASTAL BANK",
            font=("Segoe UI", 27, "bold"),
            bg="#123456",
            fg="white",
            pady=12
        )

        heading.pack(fill="x")

        subtitle = tk.Label(
            self.root,
            text="BANKING MANAGEMENT SYSTEM",
            font=("Segoe UI", 10, "bold"),
            fg="#123456",
            pady=5
        )

        subtitle.pack()

        top = ttk.Frame(self.root, padding=8)
        top.pack(fill="x")

        ttk.Label(top, text="Bank mode:").pack(side="left")

        self.mode = tk.StringVar(value="SAFE")

        ttk.Radiobutton(
            top,
            text="SAFE (synchronized)",
            variable=self.mode,
            value="SAFE",
            command=lambda: self.change_mode(True)
        ).pack(side="left", padx=5)

        ttk.Radiobutton(
            top,
            text="UNSAFE (no synchronization)",
            variable=self.mode,
            value="UNSAFE",
            command=lambda: self.change_mode(False)
        ).pack(side="left", padx=5)

        ttk.Button(
            top,
            text="Reset bank",
            command=lambda: self.reset_bank(
                "Bank reset: all accounts back to Rs. 10,000."
            )
        ).pack(side="left", padx=8)

        self.atm_label = ttk.Label(top, text="")
        self.atm_label.pack(side="right")

        # ACCOUNT SUMMARY

        summary = ttk.LabelFrame(
            self.root,
            text="Live account balances (updated every 150 ms)",
            padding=8
        )

        summary.pack(fill="x", padx=10, pady=4)

        left = ttk.Frame(summary)
        left.pack(side="left", fill="y")

        self.table = ttk.Treeview(
            left,
            columns=("id", "holder", "balance"),
            show="headings",
            height=6
        )

        for col, title, width in [
            ("id", "Account", 80),
            ("holder", "Holder", 180),
            ("balance", "Balance (Rs.)", 150)
        ]:

            self.table.heading(col, text=title)
            self.table.column(
                col,
                width=width,
                anchor="center"
            )

        self.table.pack()

        right = ttk.Frame(summary, padding=12)
        right.pack(side="left", fill="both", expand=True)

        self.total_label = ttk.Label(
            right,
            text="",
            style="Bold.TLabel"
        )
        self.total_label.pack(anchor="w", pady=4)

        self.expected_label = ttk.Label(right, text="")
        self.expected_label.pack(anchor="w", pady=4)

        self.verdict_label = ttk.Label(
            right,
            text="",
            style="Bold.TLabel"
        )
        self.verdict_label.pack(anchor="w", pady=4)

        ttk.Label(
            right,
            text="Expected = Rs. 60,000 + deposits - withdrawals"
        ).pack(anchor="w")

        # TABS

        self.tabs = ttk.Notebook(self.root)

        self.tabs.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=4
        )

        self.tabs.configure(height=430)

        self.manual = ttk.Frame(self.tabs, padding=12)
        self.sim = ttk.Frame(self.tabs, padding=12)
        self.dead = ttk.Frame(self.tabs, padding=12)

        self.tabs.add(
            self.manual,
            text="1. Banking operations (ATM / Online)"
        )

        self.tabs.add(
            self.sim,
            text="2. Concurrency simulation"
        )

        self.tabs.add(
            self.dead,
            text="3. Deadlock demo"
        )

        self._manual_tab()
        self._sim_tab()
        self._dead_tab()

        # TRANSACTION LOG - BOTTOM PANEL

        logframe = ttk.LabelFrame(
            self.root,
            text="TRANSACTION LOG",
            padding=6
        )

        logframe.pack(
            fill="both",
            expand=False,
            padx=10,
            pady=(2, 8)
        )

        log_area = ttk.Frame(logframe)
        log_area.pack(fill="both", expand=True)

        self.logtext = tk.Text(
            log_area,
            height=7,
            wrap="none",
            font=("Consolas", 9),
            bg="#f5f7fa",
            fg="#17202a",
            state="normal"
        )

        self.logtext.pack(
            side="left",
            fill="both",
            expand=True
        )

        sb = ttk.Scrollbar(
            log_area,
            orient="vertical",
            command=self.logtext.yview
        )

        sb.pack(side="right", fill="y")

        self.logtext.configure(
            yscrollcommand=sb.set
        )

        log_buttons = ttk.Frame(logframe)
        log_buttons.pack(fill="x", pady=(4, 0))

        ttk.Button(
            log_buttons,
            text="Clear Log",
            command=self.clear_log
        ).pack(side="right", padx=4)

    # ==========================================
    # ACCOUNT NAMES
    # ==========================================

    def _manual_tab(self):

        form = ttk.LabelFrame(
            self.manual,
            text="Customer transaction",
            padding=14
        )

        form.pack(anchor="nw", fill="x")

        account_names = [
            "1 - Virat Kohli",
            "2 - Rohit Sharma",
            "3 - Dale Steyn",
            "4 - Jasprit Bumrah",
            "5 - Hardik Pandya",
            "6 - Farhan"
        ]

        self.channel = tk.StringVar(value="ATM machine")

        self.account = tk.StringVar(
            value=account_names[0]
        )

        self.dest = tk.StringVar(
            value=account_names[1]
        )

        self.pin = tk.StringVar()
        self.amount = tk.StringVar(value="500")

        fields = [

            (
                "Channel",
                ttk.Combobox(
                    form,
                    textvariable=self.channel,
                    values=["ATM machine", "Online banking"],
                    state="readonly",
                    width=25
                )
            ),

            (
                "Your account",
                ttk.Combobox(
                    form,
                    textvariable=self.account,
                    values=account_names,
                    state="readonly",
                    width=25
                )
            ),

            (
                "PIN / password",
                ttk.Entry(
                    form,
                    textvariable=self.pin,
                    show="*",
                    width=28
                )
            ),

            (
                "Amount (Rs.)",
                ttk.Entry(
                    form,
                    textvariable=self.amount,
                    width=28
                )
            ),

            (
                "Transfer to account",
                ttk.Combobox(
                    form,
                    textvariable=self.dest,
                    values=account_names,
                    state="readonly",
                    width=25
                )
            )
        ]

        for r, (label, widget) in enumerate(fields):

            ttk.Label(
                form,
                text=label + ":"
            ).grid(
                row=r,
                column=0,
                sticky="w",
                padx=5,
                pady=5
            )

            widget.grid(
                row=r,
                column=1,
                sticky="w",
                padx=5,
                pady=5
            )

        buttons = ttk.Frame(form)

        buttons.grid(
            row=5,
            column=0,
            columnspan=2,
            sticky="w",
            pady=10
        )

        for label, kind in [
            ("Balance enquiry", "BALANCE"),
            ("Deposit", "DEPOSIT"),
            ("Withdraw", "WITHDRAW"),
            ("Fund transfer", "TRANSFER")
        ]:

            ttk.Button(
                buttons,
                text=label,
                command=lambda k=kind: self.manual_action(k)
            ).pack(side="left", padx=4)

        self.manual_status = ttk.Label(
            form,
            text=(
                "Each button press starts its own customer thread. "
                "ATM sessions use one of 3 simulated machines."
            ),
            wraplength=800
        )

        self.manual_status.grid(
            row=6,
            column=0,
            columnspan=3,
            sticky="w",
            pady=8
        )

        ttk.Label(
            form,
            text="Demo PIN: account n = 1000 + n (account 1 = 1001)"
        ).grid(
            row=7,
            column=0,
            columnspan=2,
            sticky="w"
        )

    # ==========================================
    # CONCURRENCY SIMULATION
    # ==========================================

    def _sim_tab(self):

        f = ttk.LabelFrame(
            self.sim,
            text="Simulation settings",
            padding=12
        )

        f.pack(fill="x")

        self.atm_n = tk.IntVar(value=6)
        self.web_n = tk.IntVar(value=6)
        self.ops = tk.IntVar(value=300)
        self.think = tk.IntVar(value=5)

        specs = [
            ("ATM customers (threads)", self.atm_n, 0, 10),
            ("Online customers (threads)", self.web_n, 0, 10),
            ("Transactions per customer", self.ops, 10, 5000),
            ("Think time (milliseconds)", self.think, 0, 200)
        ]

        for i, (lab, var, lo, hi) in enumerate(specs):

            r, c = divmod(i, 2)

            ttk.Label(
                f,
                text=lab + ":"
            ).grid(
                row=r,
                column=c * 2,
                sticky="w",
                padx=6,
                pady=6
            )

            ttk.Spinbox(
                f,
                from_=lo,
                to=hi,
                textvariable=var,
                width=10
            ).grid(
                row=r,
                column=c * 2 + 1,
                sticky="w",
                padx=6,
                pady=6
            )

        actions = ttk.Frame(self.sim)
        actions.pack(fill="x", pady=10)

        self.start_btn = ttk.Button(
            actions,
            text="Start simulation",
            command=self.start_sim
        )
        self.start_btn.pack(side="left", padx=4)

        self.stop_btn = ttk.Button(
            actions,
            text="Stop",
            command=self.stop_sim,
            state="disabled"
        )
        self.stop_btn.pack(side="left", padx=4)

        self.sim_status = ttk.Label(
            self.sim,
            text="Idle",
            style="Bold.TLabel"
        )
        self.sim_status.pack(anchor="w", pady=4)

        self.progress = ttk.Progressbar(
            self.sim,
            maximum=100
        )
        self.progress.pack(fill="x", pady=5)

        self.sim_info = tk.Text(
            self.sim,
            height=7,
            wrap="word"
        )
        self.sim_info.pack(
            fill="both",
            expand=True,
            pady=8
        )

        ttk.Label(
            self.sim,
            text=(
                "SAFE mode synchronizes shared account data. "
                "UNSAFE mode deliberately omits synchronization "
                "to demonstrate race conditions, inconsistent balances "
                "and lost updates."
            ),
            wraplength=900
        ).pack(anchor="w")

    # ==========================================
    # DEADLOCK DEMO
    # ==========================================

    def _dead_tab(self):

        ttk.Label(
            self.dead,
            text="Deadlock demonstration",
            style="Title.TLabel"
        ).pack(anchor="w", pady=8)

        ttk.Label(
            self.dead,
            text=(
                "ATM-1 transfers Rs.100 from account 1 to 2 "
                "while WEB-1 transfers Rs.100 from account 2 to 1. "
                "Naive locking can create circular wait. "
                "Ordered locking (lower account number first) "
                "prevents the cycle."
            ),
            wraplength=900
        ).pack(anchor="w", pady=8)

        row = ttk.Frame(self.dead)
        row.pack(anchor="w", pady=8)

        self.dead_btn = ttk.Button(
            row,
            text="Run DEADLOCK demo (naive lock order)",
            command=lambda: self.run_deadlock(True)
        )
        self.dead_btn.pack(side="left", padx=4)

        self.fixed_btn = ttk.Button(
            row,
            text="Run FIXED version (ordered locking)",
            command=lambda: self.run_deadlock(False)
        )
        self.fixed_btn.pack(side="left", padx=4)

        self.dead_status = ttk.Label(
            self.dead,
            text="Not run yet",
            style="Bold.TLabel"
        )
        self.dead_status.pack(anchor="w", pady=8)

        self.dead_log = tk.Text(
            self.dead,
            height=12,
            wrap="word"
        )
        self.dead_log.pack(fill="both", expand=True)

    # ==========================================
    # LOGGING
    # ==========================================

    def log(self, msg):
        self.log_queue.put(msg)

    def _append(self, widget, msg):
        widget.insert("end", msg + "\n")
        widget.see("end")

    def clear_log(self):
        self.logtext.delete("1.0", "end")
        self.log_queue = queue.Queue()

        if hasattr(self.bank, "journal"):
            while True:
                try:
                    self.bank.journal.get_nowait()
                except queue.Empty:
                    break

    def _drain_bank_log(self):

        lines = []

        while True:
            try:
                lines.append(self.bank.journal.get_nowait())
            except queue.Empty:
                break

        if lines:

            if len(lines) > 60:
                self._append(
                    self.logtext,
                    f"... {len(lines)-60} earlier transactions not shown ..."
                )

            for line in lines[-60:]:
                self._append(self.logtext, line)

    # ==========================================
    # REFRESH ACCOUNT DETAILS
    # ==========================================

    def refresh(self):

        rows = self.bank.snapshot()

        for item in self.table.get_children():
            self.table.delete(item)

        for aid, holder, balance in rows:
            self.table.insert(
                "",
                "end",
                values=(aid, holder, f"{balance:,}")
            )

        total = sum(x[2] for x in rows)
        mn = min((x[2] for x in rows), default=0)

        self.total_label.config(
            text=f"Actual total in bank: Rs. {total:,}"
        )

        self.atm_label.config(
            text=(
                f"ATM machines available: 3 "
                f"    Cash dispensed: Rs. {self.dispenser.sum():,}"
            )
        )

        if self.sim_running or self.in_flight:

            self.expected_label.config(
                text="Expected total: (transactions in progress...)"
            )

            self.verdict_label.config(
                text="Transactions in progress...",
                foreground="#444"
            )

        else:

            expected = (
                60000
                + self.bank.deposited
                - self.bank.withdrawn
            )

            self.expected_label.config(
                text=f"Expected total: Rs. {expected:,}"
            )

            if total == expected and mn >= 0:

                self.verdict_label.config(
                    text="CONSISTENT",
                    foreground="#1b5e20"
                )

            else:

                why = (
                    f"Rs. {expected-total:,} of money lost"
                    if total < expected
                    else f"Rs. {total-expected:,} of money created"
                ) if total != expected else ""

                if mn < 0:
                    why += ", negative balance" if why else "negative balance"

                self.verdict_label.config(
                    text="INCONSISTENT: " + why,
                    foreground="#b00020"
                )

    # ==========================================
    # PERIODIC UPDATE
    # ==========================================

    def _tick(self):

        self.refresh()
        self._drain_bank_log()

        while True:
            try:
                self._append(
                    self.logtext,
                    self.log_queue.get_nowait()
                )
            except queue.Empty:
                break

        if self.sim_running:

            done = (
                self.bank.ok_ops
                + self.bank.failed_ops
                - self.sim_baseline
            )

            self.progress["value"] = min(
                100,
                done * 100 / max(1, self.sim_total_ops)
            )

        self.root.after(150, self._tick)

    # ==========================================
    # RESET BANK
    # ==========================================

    def reset_bank(self, why):

        if self.in_flight:
            messagebox.showwarning(
                "Bank busy",
                "Please wait for current manual transactions to finish."
            )
            return

        self.abandon_sim()

        self.bank = new_bank(
            self.safe_mode,
            0 if self.safe_mode else 1
        )

        self.dispenser = SimulatedDispenser()
        self.manual_status.config(text=" ")

        self.log("[INFO] " + why)
        self.refresh()

    def change_mode(self, safe):

        if safe == self.safe_mode:
            return

        self.safe_mode = safe

        self.reset_bank(
            "Mode changed to "
            + (
                "SAFE (synchronized)"
                if safe
                else "UNSAFE (no synchronization)"
            )
            + " - bank reset to Rs. 10,000 per account."
        )

    # ==========================================
    # MANUAL BANKING OPERATIONS
    # ==========================================

    def manual_action(self, kind):

        try:

            acct = int(self.account.get().split(" - ")[0])
            pin = int(self.pin.get())

            to = int(self.dest.get().split(" - ")[0])

            amt = (
                0
                if kind == "BALANCE"
                else int(self.amount.get())
            )

            if kind != "BALANCE" and amt <= 0:
                raise ValueError

        except ValueError:

            messagebox.showerror(
                "Invalid input",
                "Enter a numeric PIN and a positive whole-number amount."
            )
            return

        if kind == "TRANSFER" and acct == to:
            messagebox.showerror(
                "Invalid transfer",
                "Source and destination accounts must be different."
            )
            return

        if self.bank.login(acct, pin) != Result.OK:

            messagebox.showerror(
                "Login failed",
                "Wrong PIN or account."
            )
            return

        b = self.bank
        atm = self.channel.get() == "ATM machine"
        disp = self.dispenser

        self.in_flight += 1

        def work():

            if atm:
                self.atm_slots.acquire()

            try:

                if kind == "BALANCE":

                    msg = (
                        f"Balance enquiry: account {acct} "
                        f"= Rs. {b.balance(acct):,}"
                    )

                elif kind == "DEPOSIT":

                    r = b.deposit(acct, amt)

                    msg = (
                        f"Deposit {r.value}: account {acct}, "
                        f"Rs. {amt:,}"
                    )

                elif kind == "WITHDRAW":

                    r = b.withdraw(acct, amt)

                    if r == Result.OK and atm:
                        disp.dispense(amt)

                    msg = (
                        f"Withdraw {r.value}: account {acct}, "
                        f"Rs. {amt:,}"
                    )

                else:

                    r = b.transfer(acct, to, amt)

                    msg = (
                        f"Transfer {r.value}: account {acct} "
                        f"-> {to}, Rs. {amt:,}"
                    )

                self.log(
                    f"[MANUAL] [{threading.current_thread().name}] {msg}"
                )

                self.root.after(
                    0,
                    lambda m=msg: self.manual_status.config(text=m)
                )

            except Exception as e:
                self.log(f"[ERROR] Manual transaction failed: {e}")

            finally:

                if atm:
                    self.atm_slots.release()

                self.in_flight -= 1

        threading.Thread(
            target=work,
            name="ATM-Manual" if atm else "WEB-Manual",
            daemon=True
        ).start()

    # ==========================================
    # START SIMULATION
    # ==========================================

    def start_sim(self):

        if self.sim_running:
            return

        atms = self.atm_n.get()
        web = self.web_n.get()
        ops = self.ops.get()
        think = self.think.get()

        if atms + web == 0:

            messagebox.showwarning(
                "Simulation",
                "Choose at least one customer thread."
            )
            return

        b = self.bank

        self.sim_gen += 1
        gen = self.sim_gen

        self.sim_threads = []
        self.sim_customers = []
        self.sim_stopped = False

        self.sim_baseline = b.ok_ops + b.failed_ops
        self.sim_total_ops = (atms + web) * ops
        self.sim_running = True

        n = len(b.accounts)
        disp = self.dispenser

        for i in range(atms):

            c = AtmCustomer(
                b,
                i % n + 1,
                ops,
                int(time.time_ns() % 100000000) + i,
                False,
                self.atm_slots,
                disp
            )

            c.think_ms = think
            self.sim_customers.append(c)

            self.sim_threads.append(
                threading.Thread(
                    target=c.run,
                    name=f"ATM-{i+1}",
                    daemon=True
                )
            )

        for i in range(web):

            c = OnlineCustomer(
                b,
                (i + atms) % n + 1,
                ops,
                int(time.time_ns() % 100000000) + 100 + i,
                False
            )

            c.think_ms = think
            self.sim_customers.append(c)

            self.sim_threads.append(
                threading.Thread(
                    target=c.run,
                    name=f"WEB-{i+1}",
                    daemon=True
                )
            )

        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        self.progress["value"] = 0

        self.sim_status.config(
            text=(
                f"Running {atms+web} customer threads "
                f"({atms} ATM, {web} online)..."
            )
        )

        self._append(
            self.sim_info,
            f"Started {atms+web} customer threads x {ops} "
            f"transactions, mode {'SAFE' if b.safe else 'UNSAFE'}."
        )

        for t in self.sim_threads:
            t.start()

        def monitor():

            for t in self.sim_threads:
                t.join()

            self.root.after(
                0,
                lambda: self.finish_sim(gen)
            )

        threading.Thread(
            target=monitor,
            name="sim-monitor",
            daemon=True
        ).start()

    # ==========================================
    # STOP SIMULATION
    # ==========================================

    def stop_sim(self):

        if not self.sim_running:
            return

        self.sim_stopped = True

        for c in self.sim_customers:
            c.stop_event.set()

        self.sim_status.config(
            text="Stopping simulation... current transactions will finish."
        )

    # ==========================================
    # FINISH SIMULATION
    # ==========================================

    def finish_sim(self, gen):

        if gen != self.sim_gen or not self.sim_running:
            return

        self.sim_running = False

        self.start_btn.config(state="normal")
        self.stop_btn.config(state="disabled")

        done = (
            self.bank.ok_ops
            + self.bank.failed_ops
            - self.sim_baseline
        )

        if not self.sim_stopped:
            self.progress["value"] = 100

        self.sim_status.config(
            text=(
                "Stopped by user after "
                if self.sim_stopped
                else "Finished: "
            ) + f"{done} transactions processed."
        )

        self._append(
            self.sim_info,
            (
                "Stopped"
                if self.sim_stopped
                else "Finished"
            ) + f": {done} transactions processed."
        )

        self.log("[SIM] " + self.sim_status.cget("text"))
        self.refresh()

    def abandon_sim(self):

        self.sim_gen += 1

        for c in self.sim_customers:
            c.stop_event.set()

        self.sim_threads = []
        self.sim_customers = []
        self.sim_running = False

        if hasattr(self, "start_btn"):

            self.start_btn.config(state="normal")
            self.stop_btn.config(state="disabled")
            self.progress["value"] = 0
            self.sim_status.config(text="Idle")

    # ==========================================
    # DEADLOCK DEMONSTRATION
    # ==========================================

    def run_deadlock(self, naive):

        if self.demo_running:
            return

        self.demo_running = True

        self.dead_btn.config(state="disabled")
        self.fixed_btn.config(state="disabled")

        self.dead_status.config(
            text="Running (takes about 2 seconds)..."
        )

        def demo():

            b = single_account_bank(True, 0, 5000)
            b.hold_ms = 300

            self.log(
                "[DEMO] ATM-1 and WEB-1 started: "
                + (
                    "naive lock order"
                    if naive
                    else "ordered locking"
                )
            )

            if naive:

                barrier = threading.Barrier(2)
                cancel = threading.Event()
                out = {}

                def runner(frm, to, name):

                    a = b.accounts[frm]
                    guard = a.lock.write_lock()
                    guard.__enter__()

                    try:

                        barrier.wait(timeout=2)

                        if name == "ATM-1":

                            if cancel.wait(2):
                                raise InterruptedError

                        other = b.accounts[to]
                        g = other.lock.write_lock()
                        g.__enter__()

                        try:
                            out[name] = b.move(a, other, 100)

                        finally:
                            g.__exit__(None, None, None)

                    except InterruptedError:
                        out[name] = "ABORTED"

                    except Exception as e:
                        out[name] = e

                    finally:
                        guard.__exit__(None, None, None)

                t1 = threading.Thread(
                    target=runner,
                    args=(1, 2, "ATM-1"),
                    daemon=True
                )

                t2 = threading.Thread(
                    target=runner,
                    args=(2, 1, "WEB-1"),
                    daemon=True
                )

                t1.start()
                t2.start()

                time.sleep(0.45)

                stuck = t1.is_alive() and t2.is_alive()

                if stuck:
                    self.log(
                        "Both threads hold one account lock "
                        "and wait for the other."
                    )
                    cancel.set()

                t1.join(2)
                t2.join(2)

                result = (
                    f"DEADLOCK detected. Victim ATM-1 aborted, "
                    f"WEB-1 then completed. Balances: "
                    f"acc1={b.accounts[1].balance:,}, "
                    f"acc2={b.accounts[2].balance:,}"
                    if stuck
                    else "No deadlock detected."
                )

            else:

                results = []

                def transfer(frm, to):
                    results.append(b.transfer(frm, to, 100))

                t1 = threading.Thread(
                    target=transfer,
                    args=(1, 2),
                    daemon=True
                )

                t2 = threading.Thread(
                    target=transfer,
                    args=(2, 1),
                    daemon=True
                )

                t1.start()
                t2.start()

                t1.join(3)
                t2.join(3)

                stuck = t1.is_alive() or t2.is_alive()

                result = (
                    "No deadlock: both transfers completed. "
                    f"Balances: acc1={b.accounts[1].balance:,}, "
                    f"acc2={b.accounts[2].balance:,}"
                    if not stuck
                    else "Fixed version timed out. Check locking implementation."
                )

            self.log("[DEMO] " + result)

            self.root.after(
                0,
                lambda: self._dead_done(result, naive)
            )

        threading.Thread(
            target=demo,
            name="demo-runner",
            daemon=True
        ).start()

    def _dead_done(self, result, naive):

        self.dead_status.config(
            text=result,
            foreground=(
                "#b00020"
                if naive and "DEADLOCK detected" in result
                else "#1b5e20"
            )
        )

        self._append(self.dead_log, result)

        self.dead_btn.config(state="normal")
        self.fixed_btn.config(state="normal")

        self.demo_running = False


# ==========================================
# MAIN FUNCTION
# ==========================================

def main():

    root = tk.Tk()
    BankingGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
