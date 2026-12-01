
# COASTAL BANK – Multithreaded Banking & ATM System

A Python-language conversion of the original Java Swing Banking ATM Assignment.

This project demonstrates banking operations, multithreading, synchronization, race conditions, deadlocks, ATM machine management, and thread-safe transaction processing using Python.

The objective is to preserve the core functionality and educational concepts of the original Java application while implementing them using Python's standard libraries and Tkinter GUI.

---

## Project Overview

COASTAL BANK is an educational banking simulation that demonstrates how multiple customers can perform banking transactions concurrently.

The application provides:

- ATM banking operations
- Online banking operations
- Account balance enquiry
- Cash deposits
- Cash withdrawals
- Fund transfers
- Multithreaded customer simulations
- SAFE and UNSAFE concurrency modes
- Race condition demonstrations
- Deadlock demonstrations
- Transaction journal
- Live account balance monitoring
- Automated console and GUI tests

**Important:** This is an educational simulation, not a real banking application.

---

## Project Structure

```text
Python_Banking_ATM_Complete/
│
├── app.py
│   └── Tkinter graphical user interface
│
├── banking_system.py
│   └── Banking backend, accounts, customers,
│       synchronization and transaction logic
│
├── console_tests.py
│   └── Console-based test scenarios
│
├── gui_smoke_test.py
│   └── GUI integration smoke tests
│
├── capture_screenshots.py
│   └── Python GUI screenshot capture utility
│
├── tests/
│   ├── test_banking_system.py
│   └── README.txt
│
├── screenshots/
│   └── Application screenshots (if included)
│
├── run_gui.bat
├── run_gui.sh
├── run_console_tests.bat
├── run_console_tests.sh
│
├── requirements.txt
└── README.md
```

---

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Tkinter | Graphical User Interface |
| Threading | Concurrent banking operations |
| Queue | Transaction communication |
| Semaphore | ATM machine access control |
| Locks | Shared account synchronization |
| Condition | Read-write synchronization |
| Unittest | Automated testing |

No third-party Python packages are required if the application uses only the Python standard library.

---

## System Requirements

- Python 3.10 or newer
- Windows, Linux, or macOS
- Tkinter support
- Visual Studio Code or another Python IDE (optional)

On most Windows installations, Tkinter is included with Python.

For Linux, install Tkinter if required:

```bash
sudo apt install python3-tk
```

---

## Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/chethannaik-tech/COASTAL-BANK.git
```

### Step 2: Open the Project Folder

```bash
cd COASTAL-BANK
```

### Step 3: Run the Application

```bash
python app.py
```

Alternatively, on Windows, double-click:

```text
run_gui.bat
```

---

## Banking System Configuration

The application uses six in-memory bank accounts.

| Account Number | Account Holder |
|---|---|
| 1 | Virat Kohli |
| 2 | Rohit Sharma |
| 3 | Dale Steyn |
| 4 | Jasprit Bumrah |
| 5 | Hardik Pandya |
| 6 | Farhan |

### Initial Account Configuration

- Initial balance per account: ₹10,000
- Total number of accounts: 6
- Initial bank balance: ₹60,000
- Account PIN format: 1000 + account number

### Demo PIN Details

| Account Number | PIN |
|---|---|
| 1 | 1001 |
| 2 | 1002 |
| 3 | 1003 |
| 4 | 1004 |
| 5 | 1005 |
| 6 | 1006 |

These are demonstration credentials, not secure production authentication.

---

## Main Features

### 1. ATM Banking

The ATM interface supports:

- Balance enquiry
- Cash deposit
- Cash withdrawal
- Fund transfer

Three ATM machines are represented using a semaphore.

Only a limited number of customers can access ATM resources simultaneously.

### 2. Online Banking

Online banking supports:

- Balance enquiry
- Deposits
- Withdrawals
- Fund transfers

Online withdrawals update account balances without dispensing physical ATM cash.

### 3. Multithreading

The application uses Python threading to simulate multiple customers performing transactions concurrently.

Features include:

- Separate worker threads for manual operations
- ATM customer threads
- Online customer threads
- Concurrent transaction processing
- Simulation progress monitoring
- Stop simulation functionality

### 4. SAFE Mode

SAFE mode demonstrates synchronized banking operations.

It uses appropriate locking mechanisms to protect shared account data.

Expected behaviour:

- Consistent account balances
- Protected critical sections
- No unintended lost updates
- Correct balance auditing

### 5. UNSAFE Mode

UNSAFE mode demonstrates race conditions.

Multiple threads may access and modify shared account data without adequate synchronization.

Possible results include:

- Lost updates
- Incorrect account balances
- Inconsistent bank totals

The exact results depend on thread scheduling and execution timing.

### 6. Deadlock Demonstration

The application demonstrates two locking approaches.

**Naive Locking**

- Threads acquire locks in different orders.
- Circular waiting can occur.
- Transactions may become blocked.

**Ordered Locking**

- Threads acquire locks using a consistent order.
- Circular-wait conditions are avoided for the demonstrated locking pattern.

### 7. Transaction Journal

The transaction journal records banking activity and helps observe the execution of transactions.

### 8. Live Account Monitoring

The GUI displays:

- Account numbers
- Account holder names
- Current balances
- Actual bank total
- Expected bank total
- Consistency status

---

## Concurrency Concepts Demonstrated

| Concept | Demonstration |
|---|---|
| Multithreading | Multiple customers operating simultaneously |
| Race Condition | UNSAFE banking operations |
| Synchronization | SAFE banking operations |
| Semaphore | Limiting ATM machine access |
| Mutual Exclusion | Protecting shared account data |
| Deadlock | Opposite lock acquisition order |
| Ordered Locking | Consistent lock acquisition |
| Critical Section | Deposit and withdrawal operations |

---

## Java to Python Conversion

The project converts the core Java banking components into Python equivalents.

| Original Java Component | Python Component |
|---|---|
| BankingSystem.Account | banking_system.Account |
| BankingSystem.Bank | banking_system.Bank |
| ReentrantReadWriteLock | Custom ReadWriteLock |
| LongAdder counters | Lock-protected integer counters |
| ConcurrentLinkedQueue | queue.Queue |
| AtmCustomer | AtmCustomer |
| OnlineCustomer | OnlineCustomer |
| Semaphore(3, true) | threading.Semaphore(3) |
| Java Swing BankingGUI | Tkinter BankingGUI |
| Swing Event Dispatch Thread | Tkinter main-thread updates using root.after() |
| GUITest.java | gui_smoke_test.py |

### Runtime Differences

Some Java runtime facilities do not have direct equivalents in Python's standard library.

1. Python does not expose a general-purpose equivalent to Java's ThreadMXBean for identifying JVM-style deadlock cycles and interrupting an arbitrary selected thread.

2. Python does not provide a built-in read-write lock in its standard threading library. This project implements a custom writer-preferring ReadWriteLock.

3. Python's threading.Semaphore does not guarantee FIFO fairness, unlike Java's fair semaphore configuration.

4. Python's Global Interpreter Lock (GIL) and thread scheduler affect the timing and frequency of race-condition outcomes.

5. Python Tkinter GUI updates must be handled through the main GUI thread. The application uses root.after() for scheduled GUI updates.

---

## Automated Testing

The project includes multiple testing approaches.

### 1. Python Unit Tests

Run:

```bash
python -m unittest discover -s tests -v
```

### 2. Console Test Suite

Run:

```bash
python console_tests.py
```

### 3. GUI Integration Tests

Run:

```bash
python gui_smoke_test.py
```

GUI tests require a desktop display.

For Linux test environments with Xvfb:

```bash
xvfb-run -a python gui_smoke_test.py
```

### Testing Notes

The project includes:

- Functional banking tests
- Deposit and withdrawal tests
- Fund transfer tests
- Balance consistency checks
- Concurrency scenarios
- Deadlock demonstration scenarios
- Stress testing

Test counts and passing results should be reported only after successfully executing the corresponding test suites.

---

## Recommended Demonstration

Follow these steps during a project presentation.

**Step 1:** Start the COASTAL BANK application.

**Step 2:** Show all six accounts and their initial balances.

**Step 3:** Demonstrate ATM operations using Account 1 and PIN 1001.

**Step 4:** Demonstrate:
- Balance enquiry
- Deposit
- Withdrawal
- Fund transfer

**Step 5:** Run the customer simulation in SAFE mode.

**Step 6:** Observe the account balances and consistency result.

**Step 7:** Switch to UNSAFE mode and run the simulation again.

**Step 8:** Explain the race-condition behaviour.

**Step 9:** Demonstrate naive deadlock locking.

**Step 10:** Demonstrate the ordered-locking solution.

**Step 11:** Run the console test suite.

---

## Limitations

- This is an educational banking simulation.
- Account balances are stored in memory.
- Account data resets when the application closes.
- PIN authentication is intended only for demonstration.
- No real financial transactions are performed.
- Python thread scheduling may produce different race-condition outcomes across runs.
- Python Semaphore does not guarantee FIFO fairness.
- The application does not implement production banking security.

---

## Future Improvements

- SQLite database integration
- Persistent account storage
- Secure PIN hashing
- Improved authentication
- Transaction history export
- PDF transaction reports
- Enhanced dashboard and analytics
- Additional automated concurrency tests

---

## Project Objective

The main objective of this project is to understand how multithreading, synchronization, race conditions, semaphores, and deadlocks affect a banking system.

It demonstrates how concurrent programming concepts can be applied to a practical banking simulation using Python.

---

## Author

**COASTAL BANK – Python Banking Management System**

GitHub Repository:

https://github.com/chethannaik-tech/COASTAL-BANK

---

## Disclaimer

This software is developed strictly for academic and educational purposes.

It is not intended for real banking operations, financial transactions, or production use.
