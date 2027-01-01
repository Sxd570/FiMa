import uuid
import requests


USER_ID = "d532cae4-30d5-5aac-8b96-7e2c4c2e1219"
BASE_URL = "http://localhost:8001/api/v1"
HEADERS = {"X-User-ID": USER_ID}


_NAMESPACE = uuid.UUID('12345678-1234-5678-1234-567812345678')

def generate_budget_id(user_id: str, budget_name: str, allocated_month: str) -> str:
    mapping = f"{user_id}_{budget_name}_{allocated_month}"
    return str(uuid.uuid5(_NAMESPACE, mapping))


BUDGETS = [
    # ── October 2026 ──
    {"budget_name": "Groceries",          "budget_month": "2026-10", "budget_limit": 500,     "description": "Weekly grocery shopping"},
    {"budget_name": "Rent",               "budget_month": "2026-10", "budget_limit": 1200,    "description": "Monthly apartment rent"},
    {"budget_name": "Utilities",          "budget_month": "2026-10", "budget_limit": 150,     "description": "Electricity, water, internet"},
    {"budget_name": "Transport",          "budget_month": "2026-10", "budget_limit": 200,     "description": "Fuel and public transport"},
    {"budget_name": "Entertainment",      "budget_month": "2026-10", "budget_limit": 180,     "description": "Movies, concerts, games"},
    {"budget_name": "Dining Out",         "budget_month": "2026-10", "budget_limit": 250,     "description": "Restaurants and takeaways"},
    {"budget_name": "Healthcare",         "budget_month": "2026-10", "budget_limit": 100,     "description": "Medicines, doctor visits"},
    {"budget_name": "Clothing",           "budget_month": "2026-10", "budget_limit": 150,     "description": "Apparel and accessories"},
    {"budget_name": "Subscriptions",      "budget_month": "2026-10", "budget_limit": 80,      "description": "Netflix, Spotify, etc."},
    {"budget_name": "Education",          "budget_month": "2026-10", "budget_limit": 120,     "description": "Online courses and books"},
    # ── November 2026 ──
    {"budget_name": "Groceries",          "budget_month": "2026-11", "budget_limit": 520,     "description": "Weekly grocery shopping"},
    {"budget_name": "Rent",               "budget_month": "2026-11", "budget_limit": 1200,    "description": "Monthly apartment rent"},
    {"budget_name": "Utilities",          "budget_month": "2026-11", "budget_limit": 140,     "description": "Electricity, water, internet"},
    {"budget_name": "Transport",          "budget_month": "2026-11", "budget_limit": 210,     "description": "Fuel and public transport"},
    {"budget_name": "Entertainment",      "budget_month": "2026-11", "budget_limit": 200,     "description": "Movies, concerts, games"},
    {"budget_name": "Dining Out",         "budget_month": "2026-11", "budget_limit": 270,     "description": "Restaurants and takeaways"},
    {"budget_name": "Healthcare",         "budget_month": "2026-11", "budget_limit": 90,      "description": "Medicines, doctor visits"},
    {"budget_name": "Clothing",           "budget_month": "2026-11", "budget_limit": 160,     "description": "Apparel and accessories"},
    {"budget_name": "Subscriptions",      "budget_month": "2026-11", "budget_limit": 80,      "description": "Netflix, Spotify, etc."},
    {"budget_name": "Personal Care",      "budget_month": "2026-11", "budget_limit": 70,      "description": "Haircuts, cosmetics, grooming"},
    # ── December 2026 ──
    {"budget_name": "Groceries",          "budget_month": "2026-12", "budget_limit": 510,     "description": "Weekly grocery shopping"},
    {"budget_name": "Rent",               "budget_month": "2026-12", "budget_limit": 1200,    "description": "Monthly apartment rent"},
    {"budget_name": "Utilities",          "budget_month": "2026-12", "budget_limit": 130,     "description": "Electricity, water, internet"},
    {"budget_name": "Transport",          "budget_month": "2026-12", "budget_limit": 195,     "description": "Fuel and public transport"},
    {"budget_name": "Entertainment",      "budget_month": "2026-12", "budget_limit": 220,     "description": "Movies, concerts, games"},
    {"budget_name": "Dining Out",         "budget_month": "2026-12", "budget_limit": 230,     "description": "Restaurants and takeaways"},
    {"budget_name": "Savings",            "budget_month": "2026-12", "budget_limit": 400,     "description": "Monthly savings contribution"},
    {"budget_name": "Gym & Fitness",      "budget_month": "2026-12", "budget_limit": 60,      "description": "Gym membership and classes"},
    {"budget_name": "Subscriptions",      "budget_month": "2026-12", "budget_limit": 80,      "description": "Netflix, Spotify, etc."},
    {"budget_name": "Miscellaneous",      "budget_month": "2026-12", "budget_limit": 100,     "description": "Unexpected small expenses"},
    # ── January 2027 ──
    {"budget_name": "Groceries",          "budget_month": "2027-01", "budget_limit": 510,     "description": "Weekly grocery shopping"},
    {"budget_name": "Rent",               "budget_month": "2027-01", "budget_limit": 1200,    "description": "Monthly apartment rent"},
    {"budget_name": "Utilities",          "budget_month": "2027-01", "budget_limit": 130,     "description": "Electricity, water, internet"},
    {"budget_name": "Transport",          "budget_month": "2027-01", "budget_limit": 195,     "description": "Fuel and public transport"},
    {"budget_name": "Entertainment",      "budget_month": "2027-01", "budget_limit": 220,     "description": "Movies, concerts, games"},
    {"budget_name": "Dining Out",         "budget_month": "2027-01", "budget_limit": 230,     "description": "Restaurants and takeaways"},
    {"budget_name": "Savings",            "budget_month": "2027-01", "budget_limit": 400,     "description": "Monthly savings contribution"},
    {"budget_name": "Gym & Fitness",      "budget_month": "2027-01", "budget_limit": 60,      "description": "Gym membership and classes"},
    {"budget_name": "Subscriptions",      "budget_month": "2027-01", "budget_limit": 80,      "description": "Netflix, Spotify, etc."},
    {"budget_name": "Miscellaneous",      "budget_month": "2027-01", "budget_limit": 100,     "description": "Unexpected small expenses"},
]


def seed_budgets():
    print(f"Seeding {len(BUDGETS)} budgets for user: {USER_ID}\n")
    success, failed = 0, 0

    for budget in BUDGETS:
        budget_id = generate_budget_id(USER_ID, budget["budget_name"], budget["budget_month"])
        payload = {
            "budget_name": budget["budget_name"],
            "budget_month": budget["budget_month"],
            "budget_limit": budget["budget_limit"],
            "description": budget["description"],
        }
        url = f"{BASE_URL}/budget"
        try:
            response = requests.post(url, json=payload, headers=HEADERS, timeout=10)
            if response.status_code == 200:
                print(f"  ✅  [{budget_id}]  {budget['budget_name']} ({budget['budget_month']})  →  {response.json()}")
                success += 1
            else:
                print(f"  ❌  [{budget_id}]  {budget['budget_name']} ({budget['budget_month']})  →  {response.status_code}: {response.text}")
                failed += 1
        except Exception as e:
            print(f"  💥  {budget['budget_name']}  →  {e}")
            failed += 1

    print(f"\nDone — {success} succeeded, {failed} failed.")


if __name__ == "__main__":
    seed_budgets()
