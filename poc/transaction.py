import uuid
import requests
from datetime import datetime

USER_ID = "d532cae4-30d5-5aac-8b96-7e2c4c2e1219"
BASE_URL = "http://localhost:8001/api/v1"
HEADERS = {"X-User-ID": USER_ID}

BUDGET_IDS: dict = {}

_NAMESPACE = uuid.UUID('12345678-1234-5678-1234-567812345678')

def generate_budget_id(user_id: str, budget_name: str, allocated_month: str) -> str:
    mapping = f"{user_id}_{budget_name}_{allocated_month}"
    return str(uuid.uuid5(_NAMESPACE, mapping))

def generate_transaction_id(
    user_id: str,
    budget_id: str,
    transaction_type: str,
    transaction_date: str,
    amount: float
) -> str:
    current_time = datetime.now().isoformat()
    mapping = f"{user_id}_{budget_id}_{transaction_type}_{transaction_date}_{amount}_{current_time}"
    return str(uuid.uuid5(_NAMESPACE, mapping))


def resolve_budget_id(budget_name: str, month: str) -> str:
    key = f"{budget_name}_{month}"
    if key in BUDGET_IDS:
        return BUDGET_IDS[key]
    # fall back to deterministic generation
    return generate_budget_id(USER_ID, budget_name, month)



TRANSACTIONS = [
    # ── October 2026 – expenses ──
    {"budget_key": ("Groceries",     "2026-10"), "transaction_type": "expense", "transaction_info": "Supermarket weekly run",           "transaction_amount": 88,      "transaction_date": "2026-10-03"},
    {"budget_key": ("Groceries",     "2026-10"), "transaction_type": "expense", "transaction_info": "Farmers market vegetables",         "transaction_amount": 32,      "transaction_date": "2026-10-10"},
    {"budget_key": ("Groceries",     "2026-10"), "transaction_type": "expense", "transaction_info": "Online grocery order",               "transaction_amount": 116,     "transaction_date": "2026-10-17"},
    {"budget_key": ("Rent",          "2026-10"), "transaction_type": "expense", "transaction_info": "October rent payment",              "transaction_amount": 1200,    "transaction_date": "2026-10-01"},
    {"budget_key": ("Utilities",     "2026-10"), "transaction_type": "expense", "transaction_info": "Electricity bill",                   "transaction_amount": 65,      "transaction_date": "2026-10-05"},
    {"budget_key": ("Utilities",     "2026-10"), "transaction_type": "expense", "transaction_info": "Internet bill",                      "transaction_amount": 45,      "transaction_date": "2026-10-05"},
    {"budget_key": ("Transport",     "2026-10"), "transaction_type": "expense", "transaction_info": "Monthly metro pass",                 "transaction_amount": 75,      "transaction_date": "2026-10-01"},
    {"budget_key": ("Transport",     "2026-10"), "transaction_type": "expense", "transaction_info": "Fuel refill",                         "transaction_amount": 55,      "transaction_date": "2026-10-12"},
    {"budget_key": ("Entertainment", "2026-10"), "transaction_type": "expense", "transaction_info": "Cinema tickets",                     "transaction_amount": 28,      "transaction_date": "2026-10-08"},
    {"budget_key": ("Entertainment", "2026-10"), "transaction_type": "expense", "transaction_info": "Video game purchase",                 "transaction_amount": 60,      "transaction_date": "2026-10-14"},
    {"budget_key": ("Dining Out",    "2026-10"), "transaction_type": "expense", "transaction_info": "Anniversary dinner",                  "transaction_amount": 95,      "transaction_date": "2026-10-14"},
    {"budget_key": ("Dining Out",    "2026-10"), "transaction_type": "expense", "transaction_info": "Lunch with colleagues",               "transaction_amount": 23,      "transaction_date": "2026-10-19"},
    {"budget_key": ("Healthcare",    "2026-10"), "transaction_type": "expense", "transaction_info": "Pharmacy – cold medicine",            "transaction_amount": 19,      "transaction_date": "2026-10-07"},
    {"budget_key": ("Subscriptions", "2026-10"), "transaction_type": "expense", "transaction_info": "Netflix subscription",                "transaction_amount": 16,      "transaction_date": "2026-10-02"},
    {"budget_key": ("Subscriptions", "2026-10"), "transaction_type": "expense", "transaction_info": "Spotify Premium",                    "transaction_amount": 10,      "transaction_date": "2026-10-02"},
    {"budget_key": ("Education",     "2026-10"), "transaction_type": "expense", "transaction_info": "Udemy course – Python advanced",     "transaction_amount": 20,      "transaction_date": "2026-10-11"},
    {"budget_key": ("Clothing",      "2026-10"), "transaction_type": "expense", "transaction_info": "Winter jacket sale",                  "transaction_amount": 89,      "transaction_date": "2026-10-20"},
    # ── October 2026 – income ──
    {"budget_key": None,                         "transaction_type": "income",  "transaction_info": "Monthly salary",                     "transaction_amount": 3500,    "transaction_date": "2026-10-01"},
    {"budget_key": None,                         "transaction_type": "income",  "transaction_info": "Freelance project payment",           "transaction_amount": 450,     "transaction_date": "2026-10-18"},
    # ── November 2026 – expenses ──
    {"budget_key": ("Groceries",     "2026-11"), "transaction_type": "expense", "transaction_info": "Supermarket weekly run",           "transaction_amount": 92,      "transaction_date": "2026-11-03"},
    {"budget_key": ("Groceries",     "2026-11"), "transaction_type": "expense", "transaction_info": "Organic store haul",                  "transaction_amount": 46,      "transaction_date": "2026-11-10"},
    {"budget_key": ("Rent",          "2026-11"), "transaction_type": "expense", "transaction_info": "November rent payment",                 "transaction_amount": 1200,    "transaction_date": "2026-11-01"},
    {"budget_key": ("Utilities",     "2026-11"), "transaction_type": "expense", "transaction_info": "Electricity bill",                   "transaction_amount": 58,      "transaction_date": "2026-11-05"},
    {"budget_key": ("Transport",     "2026-11"), "transaction_type": "expense", "transaction_info": "Fuel refill",                         "transaction_amount": 60,      "transaction_date": "2026-11-08"},
    {"budget_key": ("Transport",     "2026-11"), "transaction_type": "expense", "transaction_info": "Taxi to airport",                    "transaction_amount": 35,      "transaction_date": "2026-11-22"},
    {"budget_key": ("Entertainment", "2026-11"), "transaction_type": "expense", "transaction_info": "Concert tickets",                    "transaction_amount": 75,      "transaction_date": "2026-11-15"},
    {"budget_key": ("Dining Out",    "2026-11"), "transaction_type": "expense", "transaction_info": "Birthday dinner",                    "transaction_amount": 130,     "transaction_date": "2026-11-20"},
    {"budget_key": ("Dining Out",    "2026-11"), "transaction_type": "expense", "transaction_info": "Weekend brunch",                     "transaction_amount": 38,      "transaction_date": "2026-11-07"},
    {"budget_key": ("Healthcare",    "2026-11"), "transaction_type": "expense", "transaction_info": "Annual checkup copay",               "transaction_amount": 30,      "transaction_date": "2026-11-12"},
    {"budget_key": ("Subscriptions", "2026-11"), "transaction_type": "expense", "transaction_info": "Netflix subscription",                "transaction_amount": 16,      "transaction_date": "2026-11-02"},
    {"budget_key": ("Personal Care", "2026-11"), "transaction_type": "expense", "transaction_info": "Haircut",                             "transaction_amount": 25,      "transaction_date": "2026-11-14"},
    {"budget_key": ("Personal Care", "2026-11"), "transaction_type": "expense", "transaction_info": "Skincare products",                  "transaction_amount": 40,      "transaction_date": "2026-11-18"},
    # ── November 2026 – income ──
    {"budget_key": None,                         "transaction_type": "income",  "transaction_info": "Monthly salary",                     "transaction_amount": 3500,    "transaction_date": "2026-11-01"},
    {"budget_key": None,                         "transaction_type": "income",  "transaction_info": "Stock dividend payout",              "transaction_amount": 120,     "transaction_date": "2026-11-25"},
    # ── December 2026 – expenses ──
    {"budget_key": ("Groceries",     "2026-12"), "transaction_type": "expense", "transaction_info": "Supermarket weekly run",           "transaction_amount": 98,      "transaction_date": "2026-12-02"},
    {"budget_key": ("Rent",          "2026-12"), "transaction_type": "expense", "transaction_info": "December rent payment",                 "transaction_amount": 1200,    "transaction_date": "2026-12-01"},
    {"budget_key": ("Utilities",     "2026-12"), "transaction_type": "expense", "transaction_info": "Electricity bill",                   "transaction_amount": 52,      "transaction_date": "2026-12-05"},
    {"budget_key": ("Transport",     "2026-12"), "transaction_type": "expense", "transaction_info": "Monthly metro pass",                 "transaction_amount": 75,      "transaction_date": "2026-12-01"},
    {"budget_key": ("Entertainment", "2026-12"), "transaction_type": "expense", "transaction_info": "Theme park visit",                   "transaction_amount": 110,     "transaction_date": "2026-12-12"},
    {"budget_key": ("Dining Out",    "2026-12"), "transaction_type": "expense", "transaction_info": "Rooftop restaurant dinner",          "transaction_amount": 85,      "transaction_date": "2026-12-18"},
    {"budget_key": ("Savings",       "2026-12"), "transaction_type": "expense", "transaction_info": "Transfer to savings account",       "transaction_amount": 400,     "transaction_date": "2026-12-01"},
    {"budget_key": ("Gym & Fitness", "2026-12"), "transaction_type": "expense", "transaction_info": "Gym monthly membership",             "transaction_amount": 55,      "transaction_date": "2026-12-01"},
    {"budget_key": ("Subscriptions", "2026-12"), "transaction_type": "expense", "transaction_info": "YouTube Premium",                   "transaction_amount": 14,      "transaction_date": "2026-12-02"},
    {"budget_key": ("Miscellaneous", "2026-12"), "transaction_type": "expense", "transaction_info": "Stationery and office supplies",    "transaction_amount": 25,      "transaction_date": "2026-12-09"},
    # ── December 2026 – income ──
    {"budget_key": None,                         "transaction_type": "income",  "transaction_info": "Monthly salary",                     "transaction_amount": 3500,    "transaction_date": "2026-12-01"},
    {"budget_key": None,                         "transaction_type": "income",  "transaction_info": "Cashback reward payout",             "transaction_amount": 35,      "transaction_date": "2026-12-20"},
    # ── January 2027 – first of the month ──
    {"budget_key": ("Rent",          "2027-01"), "transaction_type": "expense", "transaction_info": "January rent payment",                 "transaction_amount": 1200,    "transaction_date": "2027-01-01"},
    {"budget_key": ("Transport",     "2027-01"), "transaction_type": "expense", "transaction_info": "Monthly metro pass",                 "transaction_amount": 75,      "transaction_date": "2027-01-01"},
    {"budget_key": ("Savings",       "2027-01"), "transaction_type": "expense", "transaction_info": "Transfer to savings account",       "transaction_amount": 400,     "transaction_date": "2027-01-01"},
    {"budget_key": ("Gym & Fitness", "2027-01"), "transaction_type": "expense", "transaction_info": "Gym monthly membership",             "transaction_amount": 55,      "transaction_date": "2027-01-01"},
    {"budget_key": None,                         "transaction_type": "income",  "transaction_info": "Monthly salary",                     "transaction_amount": 3500,    "transaction_date": "2027-01-01"},
]



def seed_transactions():
    print(f"Seeding {len(TRANSACTIONS)} transactions for user: {USER_ID}\n")
    success, failed = 0, 0

    for txn in TRANSACTIONS:
        if txn["budget_key"] is not None:
            budget_name, month = txn["budget_key"]
            budget_id = resolve_budget_id(budget_name, month)
        else:
            budget_id = None

        payload = {
            "budget_id": budget_id,
            "transaction_type": txn["transaction_type"],
            "transaction_info": txn["transaction_info"],
            "transaction_amount": txn["transaction_amount"],
            "transaction_date": txn["transaction_date"],
        }
        url = f"{BASE_URL}/transaction"
        label = f"{txn['transaction_info']} ({txn['transaction_date']})"
        try:
            response = requests.post(url, json=payload, headers=HEADERS, timeout=10)
            if response.status_code == 200:
                print(f"  ✅  {label}  →  {response.json()}")
                success += 1
            else:
                print(f"  ❌  {label}  →  {response.status_code}: {response.text}")
                failed += 1
        except Exception as e:
            print(f"  💥  {label}  →  {e}")
            failed += 1

    print(f"\nDone — {success} succeeded, {failed} failed.")


if __name__ == "__main__":
    seed_transactions()
