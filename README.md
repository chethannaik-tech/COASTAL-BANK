
# 🏦 COASTAL BANK – Multithreaded Banking & ATM Management System

A Python conversion of the original Java Swing Banking ATM Assignment.

COASTAL BANK is an educational banking simulation developed using Python and Tkinter. The project demonstrates multithreading, synchronization, race conditions, deadlocks, ATM operations, online banking, and concurrent transaction processing.

The main objective is to reproduce the core functionality and concurrency concepts of the original Java application using Python.

---

## 📌 Project Overview

COASTAL BANK simulates a banking environment where multiple customers perform banking operations simultaneously through ATM and Online Banking services.

The application demonstrates how concurrent programming, thread synchronization, and locking mechanisms help maintain data consistency in banking systems.

### Key Features

- ATM Banking Operations
- Online Banking Operations
- Account Balance Enquiry
- Cash Deposit
- Cash Withdrawal
- Fund Transfer
- Multithreaded Customer Simulation
- SAFE and UNSAFE Concurrency Modes
- Race Condition Demonstration
- Deadlock Demonstration
- Ordered Locking Mechanism
- ATM Machine Semaphore
- Transaction Journal
- Live Account Monitoring
- Bank Balance Consistency Checking
- Automated Console Testing
- GUI Integration Testing

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Tkinter | Graphical User Interface |
| Threading | Concurrent operations |
| Queue | Transaction communication |
| Semaphore | ATM resource management |
| Locks | Thread synchronization |
| Condition | Read-write synchronization |
| Unittest | Automated testing |
| Git & GitHub | Version control |

**Dependencies:** No third-party Python packages are required when running the standard-library implementation.

---

## 📂 Project Structure

```text
COASTAL-BANK/
│
├── app.py
│   └── Main Tkinter GUI application
│
├── banking_system.py
│   └── Banking backend and concurrency logic
│
├── console_tests.py
│   └── Console-based test suite
│
├── gui_smoke_test.py
│   └── GUI integration tests
│
├── capture_screenshots.py
│   └── Screenshot capture utility
│
├── tests/
│   ├── test_banking_system.py
│   └── README.txt
│
├── screenshots/
│   ├── 01_startup.png
│   ├── 02_manual_operations.png
│   ├── 03_simulation_running.png
│   ├── 04_simulation_safe_result.png
│   ├── 05_simulation_unsafe_result.png
│   └── 06_deadlock_demo.png
│
├── run_gui.bat
├── run_gui.sh
├── run_console_tests.bat
├── run_console_tests.sh
│
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 💳 Banking System Configuration

The application uses six in-memory demo accounts.

| Account No. | Account Holder | Initial Balance |
|---|---|---:|
| 1 | Virat Kohli | ₹10,000 |
| 2 | Rohit Sharma | ₹10,000 |
| 3 | Dale Steyn | ₹10,000 |
| 4 | Jasprit Bumrah | ₹10,000 |
| 5 | Hardik Pandya | ₹10,000 |
| 6 | Farhan | ₹10,000 |

### Initial Bank Configuration

- Total Accounts: 6
- Initial Balance Per Account: ₹10,000
- Initial Bank Balance: ₹60,000
- ATM Machines: 3
- ATM PIN Convention: 1000 + Account Number

### Demo PIN Details

| Account Number | PIN |
|---|---|
| 1 | 1001 |
| 2 | 1002 |
| 3 | 1003 |
| 4 | 1004 |
| 5 | 1005 |
| 6 | 1006 |

These credentials are for educational demonstration only.

---

## ⚙️ Main Modules

### 1. ATM Banking

ATM banking supports:

- Balance Enquiry
- Cash Deposit
- Cash Withdrawal
- Fund Transfer

Three ATM machines are represented using a semaphore to control concurrent access.

### 2. Online Banking

Online banking supports:

- Balance Enquiry
- Deposit
- Withdrawal
- Fund Transfer

Online withdrawals update account balances without dispensing physical ATM cash.

### 3. Multithreading Simulation

Multiple ATM and online customers perform transactions simultaneously.

The application demonstrates:

- Multiple customer threads
- Concurrent transaction processing
- Shared bank account access
- Simulation progress monitoring
- Stop simulation functionality

### 4. SAFE Mode

SAFE mode uses synchronization mechanisms to protect shared banking data.

Expected behaviour:

- Consistent account balances
- Protected critical sections
- No unintended lost updates
- Correct transaction processing
- Accurate balance auditing

### 5. UNSAFE Mode

UNSAFE mode demonstrates race conditions caused by unsynchronized access to shared account data.

Possible outcomes:

- Lost updates
- Incorrect bank totals
- Inconsistent account balances
- Negative balances

The exact results may vary depending on thread scheduling and execution timing.

### 6. Deadlock Demonstration

The project demonstrates two locking approaches.

**Naive Locking**

- Threads acquire locks in different orders.
- Circular waiting can occur.
- Transactions may become blocked.

**Ordered Locking**

- Locks are acquired in a consistent order.
- The demonstrated circular-wait condition is avoided.

### 7. Transaction Journal

The transaction journal records banking activities and helps observe transaction execution.

### 8. Live Account Monitoring

The dashboard displays:

- Account Number
- Account Holder
- Current Balance
- Actual Bank Total
- Expected Bank Total
- Consistency Verdict

---

## 🧠 Concurrency Concepts Demonstrated

| Concept | Description |
|---|---|
| Multithreading | Multiple customers operating simultaneously |
| Race Condition | Conflicting access to shared data |
| Synchronization | Protecting shared banking operations |
| Semaphore | Controlling ATM machine access |
| Mutual Exclusion | Preventing simultaneous critical-section access |
| Deadlock | Circular waiting between threads |
| Ordered Locking | Acquiring locks in a consistent order |
| Critical Section | Deposit, withdrawal and transfer operations |

---

## ☕ Java to Python Conversion

This project converts the core Java banking components into Python equivalents.

| Original Java Component | Python Equivalent |
|---|---|
| BankingSystem.Account | banking_system.Account |
| BankingSystem.Bank | banking_system.Bank |
| ReentrantReadWriteLock | Custom ReadWriteLock |
| LongAdder | Lock-protected integer counters |
| ConcurrentLinkedQueue | queue.Queue |
| AtmCustomer | AtmCustomer |
| OnlineCustomer | OnlineCustomer |
| Semaphore(3, true) | threading.Semaphore(3) |
| Java Swing BankingGUI | Tkinter BankingGUI |
| Swing Event Dispatch Thread | Tkinter root.after() |
| GUITest.java | gui_smoke_test.py |

### Implementation Differences

1. Python does not provide a direct standard-library equivalent to Java's ThreadMXBean for general deadlock-cycle detection and arbitrary thread interruption.

2. Python does not include a built-in read-write lock in its standard threading library. This project implements a custom writer-preferring ReadWriteLock.

3. Python's threading.Semaphore does not guarantee FIFO fairness, unlike Java's fair semaphore configuration.

4. Python's Global Interpreter Lock (GIL) and thread scheduler affect the frequency and timing of race-condition outcomes.

5. Tkinter GUI updates are scheduled through the main GUI thread using root.after().

---

## 📸 Application Screenshots

The following screenshots were captured from the Python Tkinter application.

### 1. Startup Dashboard

Shows the initial COASTAL BANK dashboard with six accounts and the opening balance.

![Startup Dashboard](screenshots/01_startup.png)

### 2. Manual Banking Operations

Demonstrates ATM and Online Banking operations.

![Manual Banking Operations](screenshots/02_manual_operations.png)

### 3. Multithreading Simulation

Shows the banking simulation while multiple customers execute transactions.

![Simulation Running](screenshots/03_simulation_running.png)

### 4. SAFE Mode Result

Demonstrates synchronized banking operations and balance consistency.

![SAFE Mode](screenshots/04_simulation_safe_result.png)

### 5. UNSAFE Mode Result

Demonstrates race-condition behaviour in concurrent banking operations.

![UNSAFE Mode](screenshots/05_simulation_unsafe_result.png)

### 6. Deadlock Demonstration

Shows the deadlock demonstration and ordered-locking solution.

![Deadlock Demo](screenshots/06_deadlock_demo.png)

---

## 💻 Installation and Execution

### Requirements

- Python 3.10 or newer
- Tkinter
- Windows, Linux, or macOS
- Visual Studio Code (optional)

### Step 1: Clone the Repository

```bash
git clone https://github.com/chethannaik-tech/COASTAL-BANK.git
```

### Step 2: Open the Project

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

### Linux / macOS

```bash
chmod +x run_gui.sh run_console_tests.sh
./run_gui.sh
```

---

## 🧪 Testing and Validation

The project includes three testing approaches:

### 1. Console Test Suite

Run:

```bash
python console_tests.py
```

**Verified result from the development environment:**

```text
=== SUMMARY: 19 passed, 0 failed ===
```

### 2. GUI Integration Tests

Run:

```bash
python gui_smoke_test.py
```

**Verified result from the development environment:**

```text
=== GUI SMOKE TEST SUMMARY: 14 passed, 0 failed ===
```

### 3. Python Unit Tests

Run:

```bash
python -m unittest discover -s tests -v
```

This command runs the Python unittest regression suite.

### Testing Summary

| Test Category | Result |
|---|---:|
| Functional Tests | 8 passed |
| Race Condition Tests | 2 passed |
| Concurrent Withdrawal Tests | 2 passed |
| Deadlock Tests | 4 passed |
| Stress Tests | 2 passed |
| Balance Audit Tests | 1 passed |
| **Console Tests** | **19 passed** |
| **GUI Tests** | **14 passed** |
| **Combined Reported Checks** | **33 passed** |

The console and GUI test results above were successfully observed during development. Unit-test results are not included in this summary.

---

## 🎯 Recommended Project Demonstration

Follow these steps during a project presentation:

1. Launch the COASTAL BANK application.
2. Show all six initial accounts.
3. Perform a balance enquiry.
4. Demonstrate deposit and withdrawal operations.
5. Perform a fund transfer between two accounts.
6. Run the customer simulation in SAFE mode.
7. Observe the consistency verdict.
8. Switch to UNSAFE mode and run the simulation.
9. Explain the race-condition behaviour.
10. Demonstrate naive deadlock locking.
11. Demonstrate the ordered-locking solution.
12. Run the console test suite.

---

## ⚠️ Limitations

- This is an educational banking simulation.
- Account data is stored in memory.
- Balances reset when the application closes.
- PIN authentication is intended for demonstration purposes only.
- No real financial transactions are performed.
- Python thread scheduling may produce different race-condition outcomes across runs.
- Python Semaphore does not guarantee FIFO fairness.
- The application does not implement production banking security.

---

## 🚀 Future Improvements

- SQLite database integration
- Persistent account storage
- Secure PIN hashing
- Improved authentication
- Transaction history export
- PDF transaction reports
- Enhanced dashboard and analytics
- Additional concurrency testing

---

## 🎓 Project Objective

The primary objective of COASTAL BANK is to understand how multithreading, synchronization, race conditions, semaphores, and deadlocks affect banking operations.

The project demonstrates practical applications of concurrent programming concepts through a Python-based banking simulation.

---

## 👨‍💻 Author

**COASTAL BANK – Python Banking & ATM Management System**

**GitHub Repository:**

https://github.com/chethannaik-tech/COASTAL-BANK

---

## 📄 Disclaimer

This software is developed strictly for academic and educational purposes.

It is not intended for real banking operations, financial transactions, or production use.
