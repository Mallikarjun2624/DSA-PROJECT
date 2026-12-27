# CampusFind — DSA-Based Campus Lost & Found Management System

**Chanakya University, Bangalore — School of Engineering**  
**Course:** Data Structures and Algorithms (V Semester, B.Tech., 2026-27)  
**Submission Type:** Individual Mini-Project  

CampusFind is a Flask + SQLite web application where every core lost-and-found operation is powered by **from-scratch Python data structures and algorithms** (no Python `dict`/`list.sort()` shortcuts replace the assessed DSA logic).

## Features (All 7 Functional Modules)

- **F1 — Report Lost & Found Items (`SinglyLinkedList`)**: Add, view, edit, and delete item records stored in a custom singly linked list (`dsa/linked_list.py`) synced with SQLite.
- **F2 — Search Items (`Linear Search` & `HashTable`)**: Substring search by name/category via linear search (`O(n)`) and exact lookup by item ID or normalized name via a separate-chaining hash table (`O(1)` avg) with collision tracking and missing-key handling.
- **F3 — Sort Items (`Bubble Sort` & `Insertion Sort`)**: Sort by item name or date in ascending/descending order using both algorithms side-by-side, comparing comparisons, swaps/shifts, runtime, and output equivalence.
- **F4 — Potential Match Suggestions (`Category HashTable`)**: Indexes found items by normalized category, filters candidates with transparent rule-based scoring (name overlap, location match, date proximity), and lists explicit reasons why each candidate was suggested. *(Suggestions are hints, not proof of ownership.)*
- **F5 — Claim Verification Queue (`LinkedQueue`, FIFO)**: Users submit claim requests for found items; requests enter a FIFO queue. A passcode-protected **Private Reviewer Portal** dequeues the oldest claim and approves (marking the item `returned`) or rejects it.
- **F6 — Undo Recently Deleted Records (`LinkedStack`, LIFO)**: Deleted records are pushed onto a LIFO stack and can be restored in reverse deletion order, re-indexing the linked list, all hash tables, and SQLite.
- **F7 — Performance Comparison**: Benchmarks hash lookup, linear search, bubble sort, and insertion sort across `n = 50, 100, 500` synthetic records and compares measured behavior with theoretical Big-O time and space complexity.

## Project Structure

```text
campusfind/
├── app.py                  # Flask routes & REST JSON API
├── config.py               # Environment-based configuration
├── database.py             # SQLite persistence layer
├── seed_data.py            # 60 synthetic records (zero real PII) + 3 demo claims
├── requirements.txt        # Flask, gunicorn
├── Procfile                # Render/WSGI start command
├── render.yaml             # Render Blueprint
├── runtime.txt             # Python 3.11.9
├── .env.example            # Example environment variables (no secrets)
├── dsa/
│   ├── models.py           # ItemRecord, ClaimRequest, normalization helpers
│   ├── linked_list.py      # F1: SinglyLinkedList
│   ├── hash_table.py       # F2 & F4: Separate-chaining HashTable
│   ├── stack_queue.py      # F5 & F6: LinkedQueue (FIFO) & LinkedStack (LIFO)
│   ├── algorithms.py       # F2 & F3: linear_search, bubble_sort, insertion_sort
│   ├── matcher.py          # F4: Category-indexed rule-based matcher
│   ├── benchmark.py        # F7: n = 50, 100, 500 benchmark runner
│   └── engine.py           # Unified CampusFindEngine coordinating DSA + DB
├── templates/              # Responsive Jinja2 HTML views
├── static/                 # CSS & JS assets
└── tests/
    └── test_campusfind.py  # Automated unit & integration tests
```

## Local Setup

```bash
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env          # Edit SECRET_KEY & REVIEWER_PASSCODE
export REVIEWER_PASSCODE="your-strong-passcode"
python3 app.py
```

Open `http://127.0.0.1:5000` in your browser. On first launch, SQLite automatically seeds **60 synthetic lost & found records** (including duplicate names and no-match cases) and **3 demo pending claims**.

## Running Automated Tests

```bash
python3 -m unittest discover -s tests -v
```

## Complexity Summary

| Operation | Data Structure / Algorithm | Best | Average | Worst | Aux. Space |
| --- | --- | --- | --- | --- | --- |
| Insert Item (tail) | Singly Linked List | `O(1)` | `O(1)` | `O(1)` | `O(n)` |
| Find / Delete Item | Singly Linked List | `O(1)` | `O(n)` | `O(n)` | `O(1)` |
| Search Name / Category | Linear Search | `O(n)` | `O(n)` | `O(n)` | `O(1)` |
| Exact Lookup (ID / Name / Category) | Hash Table (Separate Chaining) | `O(1)` | `O(1)` | `O(n)` | `O(n + m)` |
| Sort by Name / Date | Bubble Sort (early exit) | `O(n)` | `O(n²)` | `O(n²)` | `O(1)` |
| Sort by Name / Date | Insertion Sort | `O(n)` | `O(n²)` | `O(n²)` | `O(1)` |
| Claim Enqueue / Dequeue | Linked Queue (FIFO) | `O(1)` | `O(1)` | `O(1)` | `O(n)` |
| Undo Push / Pop | Linked Stack (LIFO) | `O(1)` | `O(1)` | `O(1)` | `O(n)` |

## Deployment (GitHub + Render)

1. Initialize a Git repository and push to GitHub (never commit `.env` or `.db` files):
   ```bash
   git init
   git add .
   git commit -m "Initial CampusFind DSA mini-project with F1-F7 modules"
   git branch -M main
   git remote add origin https://github.com/<your-username>/campusfind-dsa.git
   git push -u origin main
   ```
2. On [Render](https://render.com), choose **New → Web Service** (or **Blueprint** using `render.yaml`).
3. Set build command `pip install -r requirements.txt` and start command `gunicorn app:app`.
4. Add environment variables `SECRET_KEY` and `REVIEWER_PASSCODE` in the Render dashboard.
5. **Live URL:** https://campusfind-dsa-nnqt.onrender.com

The Render free instance spins down after inactivity, so its first request after a pause may take 50 seconds or more. Its filesystem is ephemeral; SQLite records can be lost when the service restarts or redeploys, after which the synthetic demo data is seeded again.

## Privacy & Academic Notes

- All 60 seeded records use **synthetic campus aliases** (`Student-A01`, `Demo-Student-12`, etc.) — no real personal data.
- Claim verification is restricted behind session-based reviewer authentication configured via `REVIEWER_PASSCODE`.
