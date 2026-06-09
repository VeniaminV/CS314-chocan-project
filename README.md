# ChocAn Data Processing System

A console-based healthcare data processing simulation built in Python for CS 314 (Software Development). The system manages members, providers, and services for a fictional organization called Chocoholics Anonymous (ChocAn).

---

## Features

- **Provider Terminal** — validate members, bill services, and generate the provider directory
- **Manager Terminal** — run weekly accounting reports individually or all at once
- **Operator Terminal** — add, update, and remove member and provider records
- **Report Generation** — automatically generates member reports, provider reports, a summary report, and an EFT payment file
- **Data Persistence** — all records are saved to text files and reloaded on startup

---

## Project Structure

```
cs314-chocan-proj/
├── main.py          # Entry point, main menu loop
├── list.py          # All terminal logic and helper functions
├── models.py        # Data classes: Person, Member, Provider, Service, Report
├── IOdata.py        # File reading and writing
├── reports.py       # Report generation functions
├── test_chocan.py   # 80-test pytest suite
├── members.txt      # Member records
├── providers.txt    # Provider records
├── services.txt     # Service directory
└── reports.txt      # Weekly service transaction records
```

---

## How to Run

**1. Clone the repo**
```
git clone https://github.com/your-username/cs314-chocan-proj.git
cd cs314-chocan-proj
```

**2. Run the program**
```
python main.py
```

**3. Use the main menu to select a terminal mode**
```
==========       CHOCAN MENU         ==========
1. Provider Terminal
2. Manager Terminal
3. Operator Terminal
4. Exit
```

---

## How to Run Tests

```
python -m pytest test_chocan.py -v
```

The test suite includes **80 tests** across three levels:

| Level | What it tests |
|---|---|
| Unit | Models, sort helpers, search helpers, file I/O |
| Smoke | Member validation, service billing, operator CRUD |
| System | Full weekly accounting, provider directory, data persistence |

---

## Data Files

The system reads and writes four text files:

| File | Format | Description |
|---|---|---|
| `members.txt` | CSV | member_id, name, street, city, state, zip, status |
| `providers.txt` | CSV | provider_id, name, street, city, state, zip |
| `services.txt` | CSV | service_code, service_name, fee |
| `reports.txt` | Labeled blocks | Weekly service transaction records |

---

## Generated Output Files

When reports are run from the Manager Terminal, the following files are created:

| File | Description |
|---|---|
| `MemberName_MM-DD-YYYY.txt` | One per member who received services |
| `ProviderName_MM-DD-YYYY.txt` | One per provider who billed services |
| `SummaryReport_MM-DD-YYYY.txt` | Manager summary of all provider totals |
| `EFT_MM-DD-YYYY.txt` | Payment file for banking |
| `ProviderDirectory.txt` | Alphabetical list of all services and fees |

---

## Tech Stack

- **Language:** Python 3
- **Testing:** pytest
- **Data storage:** Plain text files
- **No external dependencies**

---

## Team

Group 6 — CS 314 Software Development
