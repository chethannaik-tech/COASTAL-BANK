# Multithreaded Banking / ATM Application — Python conversion

This folder is a Python-language conversion of the source project `BankingATM_Assignment.zip` (the Java Swing assignment), not a redesign into a different banking application. The Java source files were inspected and the Python files below reproduce the same core classes, operations, concurrency demonstrations, GUI sections, defaults and test scenarios.

## Project contents

```text
Python_Banking_ATM_Complete/
├── app.py                         # Tkinter GUI; equivalent role to BankingGUI.java
├── banking_system.py              # Bank, Account, customers, workload; equivalent to BankingSystem.java
├── console_tests.py                # Translated 19-check console test suite
├── gui_smoke_test.py               # Tkinter GUI integration smoke test (14 checks)
├── capture_screenshots.py          # Capture actual Python GUI screenshots
├── tests/
│   ├── test_banking_system.py      # Python unittest regression suite
│   └── README.txt
├── screenshots/                    # Six real Python Tkinter GUI screenshots
├── Banking_ATM_Assignment.docx     # Python-conversion project report
├── Banking_ATM_Assignment.pdf      # Same report as PDF
├── run_gui.bat / run_gui.sh
├── run_console_tests.bat / run_console_tests.sh
└── requirements.txt
```

## Requirements

- Python 3.10 or newer.
- Tkinter (normally included with the Windows Python installer; on Linux install the system `python3-tk` package if missing).
- No third-party Python packages are required to run the application.

## Run on Windows

1. Extract the ZIP.
2. Open the extracted `Python_Banking_ATM_Complete` folder.
3. Double-click `run_gui.bat`, or open a terminal in that folder and run:

```bash
python app.py
```

Run tests with `run_console_tests.bat`, or:

```bash
python -m unittest discover -s tests -v
python console_tests.py
python gui_smoke_test.py  # run on a desktop display; xvfb-run -a python gui_smoke_test.py on Linux test servers
```

## Run on Linux / macOS

```bash
chmod +x run_gui.sh run_console_tests.sh
./run_gui.sh
./run_console_tests.sh
```

## Same application behaviour retained

- Six in-memory accounts: 1 Asha, 2 Bharat, 3 Shashank, 4 Deepak, 5 Esha, 6 Farhan.
- Opening balance ₹10,000 each; bank opening total ₹60,000.
- PIN of account `n` is `1000 + n` (account 1 PIN = `1001`).
- Manual operations through ATM machine or Online banking: balance enquiry, deposit, withdrawal and fund transfer.
- One worker thread for each manual operation and one thread per simulated customer.
- Six ATM and six online customer defaults; 300 transactions per customer; 5 ms think time.
- Three ATM machines are represented by a counting semaphore. ATM cash withdrawals update the simulated dispenser; online withdrawals do not dispense physical cash.
- SAFE and UNSAFE modes, live account table, actual-versus-expected total, negative-balance detection, transaction journal, simulation progress and Stop action.
- Deadlock-prone opposite lock ordering and the fixed ordered-locking version.
- Console test scenarios A–F, including functional checks, lost updates, overdraft, deadlock, stress rounds and consistent balance auditing.

## Java → Python mapping

| Original Java component | Python conversion |
|---|---|
| `BankingSystem.Account` | `banking_system.Account` |
| `BankingSystem.Bank` | `banking_system.Bank` |
| `ReentrantReadWriteLock` | Custom writer-preferring `ReadWriteLock` built with `threading.Condition` |
| `LongAdder` counters | Integer counters protected by a `threading.Lock` |
| `ConcurrentLinkedQueue` | `queue.Queue` |
| `AtmCustomer`, `OnlineCustomer` | `AtmCustomer`, `OnlineCustomer` Python worker classes |
| `Semaphore(3, true)` | `threading.Semaphore(3)` |
| Java Swing `BankingGUI` | Tkinter `BankingGUI` |
| Swing Event Dispatch Thread updates | Tkinter main-thread updates via `root.after()` |
| `GUITest.java` | `gui_smoke_test.py` (14 automated GUI integration checks)

## Important implementation differences (language/runtime)

The application is functionally converted, but some Java runtime facilities do not have a direct standard-library Python equivalent:

1. Java's `ThreadMXBean` can identify JVM deadlock cycles and interrupt a selected thread. Python does not expose an equivalent general-purpose thread interrupt/deadlock detector. The Python GUI demonstrates the same circular-wait scenario using coordinated locks and a cancellation event; it releases the selected ATM victim so the other transaction can continue. The console test checks the same resulting balances.
2. Python's standard library does not include a built-in read/write lock. This conversion supplies a writer-preferring read/write lock with the same required read/write semantics for the account critical sections.
3. Python's GIL and thread scheduler affect how often unsafe race outcomes appear. The UNSAFE mode widens the read/modify/write timing window, as the Java project does, but exact corrupt totals vary by run and platform.
4. The original Java GUI test suite drove Swing widgets and saved Java screenshots. The Python version includes the translated console suite, a Python `unittest` suite and a 14-check GUI smoke test. The six screenshots in `screenshots/` are captured from the Python Tkinter GUI; `capture_screenshots.py` can regenerate them. Java Swing screenshots are intentionally not reused.
5. Like the original, this is an in-memory educational simulation, not a real banking application. Balances reset when the program closes; PIN handling is not production security.

## Recommended demo

1. Start the GUI and show the six initial balances and CONSISTENT verdict.
2. Use account 1 / PIN 1001 to check balance, deposit, withdraw and transfer.
3. Run the simulation in SAFE mode and show the consistency result.
4. Switch to UNSAFE mode (this resets the bank) and run the simulation again; observe timing-dependent corruption.
5. Run the naive deadlock demo, then the fixed ordered-locking version.
6. Run `python console_tests.py` to show the 19 translated console checks.
