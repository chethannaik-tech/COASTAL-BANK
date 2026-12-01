
"""Python translation of BankingSystem.java from BankingATM_Assignment."""

from __future__ import annotations

import random
import threading
import time

from enum import Enum
from queue import Queue
from dataclasses import dataclass


# ==========================================
# TRANSACTION RESULT
# ==========================================

class Result(str, Enum):
    OK = "OK"
    INSUFFICIENT_FUNDS = "INSUFFICIENT_FUNDS"
    INVALID_AMOUNT = "INVALID_AMOUNT"
    NO_SUCH_ACCOUNT = "NO_SUCH_ACCOUNT"
    SAME_ACCOUNT = "SAME_ACCOUNT"
    BAD_PIN = "BAD_PIN"


# ==========================================
# READ WRITE LOCK
# ==========================================

class ReadWriteLock:
    """Writer-preferring read/write lock."""

    def __init__(self):
        self._cv = threading.Condition(threading.RLock())
        self._readers = 0
        self._writer = None
        self._write_depth = 0
        self._waiting = 0

    class _Guard:

        def __init__(self, lock, write):
            self.lock = lock
            self.write = write

        def __enter__(self):
            l = self.lock
            tid = threading.get_ident()

            with l._cv:

                if self.write:

                    if l._writer == tid:
                        l._write_depth += 1
                        return self

                    l._waiting += 1

                    try:
                        while l._writer is not None or l._readers:
                            l._cv.wait()

                        l._writer = tid
                        l._write_depth = 1

                    finally:
                        l._waiting -= 1

                else:

                    while (
                        (l._writer is not None and l._writer != tid)
                        or (l._waiting and l._writer != tid)
                    ):
                        l._cv.wait()

                    l._readers += 1

            return self

        def __exit__(self, *exc):
            l = self.lock
            tid = threading.get_ident()

            with l._cv:

                if self.write:

                    if l._writer == tid:

                        l._write_depth -= 1

                        if l._write_depth == 0:
                            l._writer = None
                            l._cv.notify_all()

                else:

                    l._readers -= 1

                    if l._readers == 0:
                        l._cv.notify_all()

    def read_lock(self):
        return self._Guard(self, False)

    def write_lock(self):
        return self._Guard(self, True)


# ==========================================
# ACCOUNT CLASS
# ==========================================

@dataclass
class Account:

    id: int
    holder: str
    pin: int
    balance: int

    def __post_init__(self):
        self.lock = ReadWriteLock()

    def pin_ok(self, p):
        return self.pin == p

    def raw_balance(self):
        return self.balance

    def raw_set(self, v):
        self.balance = v


# ==========================================
# SIMULATED ATM DISPENSER
# ==========================================

class SimulatedDispenser:

    def __init__(self):
        self._value = 0
        self._lock = threading.Lock()

    def dispense(self, amount):

        with self._lock:
            self._value += amount

    def sum(self):

        with self._lock:
            return self._value


# ==========================================
# BANK CLASS
# ==========================================

class Bank:

    def __init__(self, safe=True, race_window_ms=0):

        self.safe = safe
        self.race_window_ms = race_window_ms
        self.hold_ms = 0

        self.accounts = {}
        self._stats_lock = threading.Lock()

        self.deposited = 0
        self.withdrawn = 0
        self.ok_ops = 0
        self.failed_ops = 0

        self.journal = Queue()

    def open(self, id, holder, opening):

        self.accounts[id] = Account(
            id,
            holder,
            1000 + id,
            opening
        )

    def window(self):

        if self.race_window_ms > 0:
            time.sleep(self.race_window_ms / 1000)
        else:
            time.sleep(0)

    def rec(self, op, acct, amt, r):

        with self._stats_lock:

            if r == Result.OK:
                self.ok_ops += 1
            else:
                self.failed_ops += 1

        self.journal.put(
            f"{threading.current_thread().name} "
            f"{op} acct={acct} amt={amt} -> {r.value}"
        )

        return r

    # LOGIN

    def login(self, id, pin):

        a = self.accounts.get(id)

        if a is None:
            return Result.NO_SUCH_ACCOUNT

        return Result.OK if a.pin_ok(pin) else Result.BAD_PIN

    # DEPOSIT

    def deposit(self, id, amt):

        a = self.accounts.get(id)

        if a is None:
            return self.rec(
                'DEPOSIT', id, amt,
                Result.NO_SUCH_ACCOUNT
            )

        if amt <= 0:
            return self.rec(
                'DEPOSIT', id, amt,
                Result.INVALID_AMOUNT
            )

        if self.safe:

            with a.lock.write_lock():
                a.raw_set(a.raw_balance() + amt)

        else:

            b = a.raw_balance()
            self.window()
            a.raw_set(b + amt)

        with self._stats_lock:
            self.deposited += amt

        return self.rec('DEPOSIT', id, amt, Result.OK)

    # WITHDRAW

    def withdraw(self, id, amt):

        a = self.accounts.get(id)

        if a is None:
            return self.rec(
                'WITHDRAW', id, amt,
                Result.NO_SUCH_ACCOUNT
            )

        if amt <= 0:
            return self.rec(
                'WITHDRAW', id, amt,
                Result.INVALID_AMOUNT
            )

        if self.safe:

            with a.lock.write_lock():

                if a.raw_balance() < amt:
                    r = Result.INSUFFICIENT_FUNDS

                else:
                    a.raw_set(a.raw_balance() - amt)
                    r = Result.OK

        else:

            if a.raw_balance() < amt:
                r = Result.INSUFFICIENT_FUNDS

            else:
                self.window()
                a.raw_set(a.raw_balance() - amt)
                r = Result.OK

        if r == Result.OK:

            with self._stats_lock:
                self.withdrawn += amt

        return self.rec('WITHDRAW', id, amt, r)

    # CHECK BALANCE

    def balance(self, id):

        a = self.accounts.get(id)

        if a is None:
            raise ValueError(f'no such account {id}')

        if self.safe:

            with a.lock.read_lock():
                v = a.raw_balance()

        else:
            v = a.raw_balance()

        self.rec('BALANCE', id, 0, Result.OK)

        return v

    # INTERNAL TRANSFER

    def move(self, f, t, amt):

        if f.raw_balance() < amt:
            return Result.INSUFFICIENT_FUNDS

        f.raw_set(f.raw_balance() - amt)
        t.raw_set(t.raw_balance() + amt)

        return Result.OK

    # MONEY TRANSFER

    def transfer(self, from_id, to_id, amt):

        f = self.accounts.get(from_id)
        t = self.accounts.get(to_id)

        if f is None or t is None:
            return self.rec(
                'TRANSFER', from_id, amt,
                Result.NO_SUCH_ACCOUNT
            )

        if from_id == to_id:
            return self.rec(
                'TRANSFER', from_id, amt,
                Result.SAME_ACCOUNT
            )

        if amt <= 0:
            return self.rec(
                'TRANSFER', from_id, amt,
                Result.INVALID_AMOUNT
            )

        if self.safe:

            first, second = (
                (f, t) if from_id < to_id else (t, f)
            )

            with first.lock.write_lock():

                if self.hold_ms:
                    time.sleep(self.hold_ms / 1000)

                with second.lock.write_lock():
                    r = self.move(f, t, amt)

        else:

            fb = f.raw_balance()

            if fb < amt:
                r = Result.INSUFFICIENT_FUNDS

            else:
                self.window()
                f.raw_set(f.raw_balance() - amt)

                self.window()
                t.raw_set(t.raw_balance() + amt)

                r = Result.OK

        return self.rec('TRANSFER', from_id, amt, r)

    # DEADLOCK-PRONE TRANSFER

    def transfer_deadlock_prone(
        self, from_id, to_id, amt, cancel_event=None
    ):

        f = self.accounts[from_id]
        t = self.accounts[to_id]

        got_f = f.lock.write_lock()
        got_f.__enter__()

        try:

            if cancel_event and cancel_event.wait(
                self.hold_ms / 1000
            ):
                raise InterruptedError

            if not cancel_event:
                time.sleep(self.hold_ms / 1000)

            got_t = t.lock.write_lock()
            got_t.__enter__()

            try:
                return self.move(f, t, amt)

            finally:
                got_t.__exit__(None, None, None)

        finally:
            got_f.__exit__(None, None, None)

    # AUDIT TOTAL

    def audit_total(self):

        aa = [
            self.accounts[k]
            for k in sorted(self.accounts)
        ]

        guards = [
            a.lock.read_lock()
            for a in aa
        ]

        for g in guards:
            g.__enter__()

        try:
            return sum(
                a.raw_balance()
                for a in aa
            )

        finally:
            for g in reversed(guards):
                g.__exit__(None, None, None)

    def raw_total(self):

        return sum(
            a.raw_balance()
            for a in self.accounts.values()
        )

    def raw_min(self):

        return min(
            (a.raw_balance() for a in self.accounts.values()),
            default=0
        )

    # ACCOUNT SNAPSHOT

    def snapshot(self):

        aa = [
            self.accounts[k]
            for k in sorted(self.accounts)
        ]

        guards = (
            [a.lock.read_lock() for a in aa]
            if self.safe else []
        )

        for g in guards:
            g.__enter__()

        try:

            return [
                (a.id, a.holder, a.raw_balance())
                for a in aa
            ]

        finally:

            for g in reversed(guards):
                g.__exit__(None, None, None)


# ==========================================
# CUSTOMER CLASS
# ==========================================

class Customer:

    def __init__(
        self, bank, home, ops, seed,
        transfer_only=False
    ):

        self.bank = bank
        self.home = home
        self.ops = ops

        self.rnd = random.Random(seed)
        self.transfer_only = transfer_only

        self.think_ms = 0
        self.stop_event = threading.Event()

    def other_account(self):

        o = self.rnd.randint(
            1, len(self.bank.accounts)
        )

        while o == self.home:
            o = self.rnd.randint(
                1, len(self.bank.accounts)
            )

        return o

    def txn(self, r, amt, other):

        self.bank.login(
            self.home,
            1000 + self.home
        )

        if self.transfer_only:

            if r < 80:
                self.bank.transfer(
                    self.home, other, amt
                )
            else:
                self.bank.balance(self.home)

        elif r < 30:

            self.bank.balance(self.home)

        elif r < 55:

            if self.bank.withdraw(
                self.home, amt
            ) == Result.OK:
                self.on_cash_withdrawn(amt)

        elif r < 80:

            self.bank.deposit(self.home, amt)

        else:

            self.bank.transfer(
                self.home, other, amt
            )

    def on_cash_withdrawn(self, amt):
        pass

    def execute(self, txn):
        raise NotImplementedError

    def run(self):

        for _ in range(self.ops):

            if self.stop_event.is_set():
                break

            r = self.rnd.randrange(100)
            amt = 10 + self.rnd.randrange(491)
            other = self.other_account()

            try:
                self.execute(
                    lambda: self.txn(r, amt, other)
                )

            except InterruptedError:
                break

            if self.think_ms:
                time.sleep(self.think_ms / 1000)


# ==========================================
# ATM CUSTOMER
# ==========================================

class AtmCustomer(Customer):

    def __init__(
        self, b, home, ops, seed,
        to, slots, dispenser
    ):

        super().__init__(
            b, home, ops, seed, to
        )

        self.slots = slots
        self.dispenser = dispenser

    def execute(self, txn):

        self.slots.acquire()

        try:
            txn()

        finally:
            self.slots.release()

    def on_cash_withdrawn(self, amt):

        self.dispenser.dispense(amt)


# ==========================================
# ONLINE CUSTOMER
# ==========================================

class OnlineCustomer(Customer):

    def execute(self, txn):
        txn()


# ==========================================
# WORKLOAD OUTCOME
# ==========================================

@dataclass
class Outcome:

    completed: bool = False
    ms: int = 0
    audits: int = 0
    violations: int = 0


# ==========================================
# RUN WORKLOAD
# ==========================================

def run_workload(
    bank, atms, online, ops_each, seed,
    transfer_only=False, audit=False,
    expected_total=60000
):

    n = len(bank.accounts)

    slots = threading.Semaphore(3)
    disp = SimulatedDispenser()
    threads = []

    for i in range(atms):

        threads.append(
            threading.Thread(
                target=AtmCustomer(
                    bank,
                    i % n + 1,
                    ops_each,
                    seed + i,
                    transfer_only,
                    slots,
                    disp
                ).run,
                name=f'ATM-{i+1}',
                daemon=True
            )
        )

    for i in range(online):

        threads.append(
            threading.Thread(
                target=OnlineCustomer(
                    bank,
                    (i + atms) % n + 1,
                    ops_each,
                    seed + 100 + i,
                    transfer_only
                ).run,
                name=f'WEB-{i+1}',
                daemon=True
            )
        )

    out = Outcome()

    running = threading.Event()
    running.set()

    counts = [0, 0]
    cntlock = threading.Lock()

    def auditor():

        while running.is_set():

            if bank.audit_total() != expected_total:

                with cntlock:
                    counts[1] += 1

            with cntlock:
                counts[0] += 1

    aud = threading.Thread(
        target=auditor,
        name='AUDITOR',
        daemon=True
    )

    t0 = time.monotonic()

    if audit:
        aud.start()

    for t in threads:
        t.start()

    out.completed = True

    for t in threads:

        t.join(30)

        if t.is_alive():
            out.completed = False

    running.clear()

    if audit:
        aud.join(5)

    out.ms = int(
        (time.monotonic() - t0) * 1000
    )

    out.audits, out.violations = counts

    return out


# ==========================================
# CREATE COASTAL BANK
# ==========================================

def new_bank(safe=True, window_ms=0):

    b = Bank(safe, window_ms)

    names = [
        'Virat Kohli',
        'Rohit Sharma',
        'Dale Steyn',
        'Jasprit Bumrah',
        'Hardik Pandya',
        'AB De Villiers'
    ]

    for i, name in enumerate(names, 1):
        b.open(i, name, 10000)

    return b


# ==========================================
# SINGLE ACCOUNT BANK
# ==========================================

def single_account_bank(
    safe=True,
    window_ms=0,
    opening=1000
):

    b = Bank(safe, window_ms)

    b.open(1, 'Virat Kohli', opening)
    b.open(2, 'Rohit Sharma', opening)

    return b
