# FiMa: API Guide for UI Design

Audience: UI designers and developers building the FiMa web app.

## What we are building

FiMa is a minimalist, manual-first personal finance tracker. People record every income and expense themselves, to stay intentional about their money. There are no bank connections or automatic imports.

The app lets a user:

- **Set monthly budgets** for spending categories they name themselves, and see which are close to or over their limit.
- **Record transactions** (income and expenses); each expense counts against a budget.
- **Track savings goals** with a target and the amount saved so far.

This guide describes what data each domain returns, what it means, and which operations are supported.

**Base URL:** `http://localhost:8000/api/v1`

## Conventions

- Identity: there is no token. Login/signup return a `user_id`, which goes in the `X-User-ID` header of every other call.
- Amounts are whole numbers up to 2147483647; fractions are rejected. Months are `YYYY-MM`. Dates are real `YYYY-MM-DD` dates.
- Names and transaction descriptions are 1-255 characters, with surrounding spaces removed and no line breaks or control characters.
- Lists accept `page_number` (starts at 1) and `page_size` (default 10, maximum 1000) and return `has_more` (use for "Load more" / infinite scroll).
- Errors come in two shapes: `{"detail": "..."}` and `{"error_message": "..."}`. Show a generic message for either. Validation errors (422) return a list under `detail`.

| Status | Meaning |
|---|---|
| 400 | Bad input, or a goal's saved total would exceed the largest supported amount |
| 401 | Wrong password |
| 404 | User, budget, goal or transaction not found |
| 409 | Already exists (email, budget, goal name), or the budget has transactions |
| 422 | A field is missing or invalid |
| 500 | Server error; the body carries no detail (look up the `X-Correlation-ID` in the logs) |

---

## 1. Auth

Identifies the user.

| Operation | Endpoint | Input | Returns | Status |
|---|---|---|---|---|
| Sign up | `POST /signup` | `user_email`, `password`, `user_name` | `{user_id}` | Supported |
| Log in | `POST /login` | `user_email`, `password` | `{user_id}` | Supported |
| Log out / refresh / reset password / profile | n/a | n/a | n/a | Not supported |

Errors: login can return 404 (no such user) or 401 (wrong password). Signup returns 409 if the email exists.

---

## 2. Budgets

A budget is a **spending category with a monthly limit** (for example "Food, 500, 2026-11"). Expenses are logged against a budget.

| Operation | Endpoint | Input | Status |
|---|---|---|---|
| Monthly overview | `GET /budget/overview?month=YYYY-MM` | `month` (required) | Supported |
| List budgets (ID and name) | `GET /budget?month=&page_number=&page_size=` | `month`, paging | Supported |
| Get one budget | `GET /budget/{budget_id}` | none | Supported |
| Create budget | `POST /budget` | `budget_name`, `budget_month`, `budget_limit`, optional `description` | Supported |
| Edit limit | `PATCH /budget/{budget_id}` | `new_budget_limit` | Supported |
| Delete budget | `DELETE /budget/{budget_id}` | none | Supported |
| Rename / change description / change month | n/a | n/a | Not supported (only the limit can be edited) |

**Overview returns** (summary card for the month):

| Field | Meaning |
|---|---|
| `budget_total_budget` | Sum of all limits |
| `budget_total_spent` | Sum spent |
| `budget_remaining_amount` | Total minus spent (`null` if no budgets) |
| `budget_percentage_spent` | % of total used (`null` if no budgets or all limits are 0) |
| `budget_near_limit_count` | Budgets at 90% or more but not over |
| `budget_over_limit_count` | Budgets over their limit |
| `budget_date` | The month |

**List returns** `{budgets: [{budget_id, budget_name}], has_more}`.

**Get one budget returns:** `budget_id`, `budget_name`, `budget_allocated_amount`, `budget_spent_amount`, `budget_remaining_amount`, `budget_percentage_spent`, `budget_allocated_month`, `is_limit_reached` (90% or more: warning), `is_over_limit` (danger).

Names are unique per month, ignoring case (409). A budget that has transactions cannot be deleted (409).

Design three visual states per budget: **normal**, **warning**, **over**. Budget and goal lists are sorted by name. Create returns `{message, budget_id}`; edit and delete return `{message}`.

---

## 3. Transactions

An **income or expense** entry. Logging an expense automatically increases the linked budget's spent amount, which can flip it to warning or over.

| Operation | Endpoint | Input | Status |
|---|---|---|---|
| List transactions | `GET /transaction` | optional `page_number`, `page_size`, `from_date`, `to_date`, `budget_id`, `transaction_type` (`expense` or `income`) | Supported |
| Create transaction | `POST /transaction` | `transaction_type` (`expense` or `income`), `transaction_info`, `transaction_amount`, `transaction_date`, `budget_id` | Supported |
| Edit transaction | `PUT /transaction/{transaction_id}` | n/a | Supported; only the fields sent are changed |
| Delete transaction | `DELETE /transaction/{transaction_id}` | n/a | Supported |

**List item returns:** `transaction_id`, `budget_id`, `budget_name` (category), `transaction_type`, `transaction_info` (description), `transaction_amount`, `transaction_date`. The list is newest first and includes `has_more`.

**Create returns:** `{message, transaction_id}`.

Things to know:
- An **expense needs a budget** (422 without one). Income may have none; it is listed with `budget_name: null`.
- `budget_id` must be one of the user's own budgets (404 otherwise).
- Don't design edit or delete for transactions yet.

---

## 4. Goals

A **savings goal** with a target and a running saved amount (for example "Laptop: 300 of 1,500").

| Operation | Endpoint | Input | Status |
|---|---|---|---|
| Overview | `GET /goal/overview` | none | Supported |
| List goals (ID and name) | `GET /goal?page_number=&page_size=` | paging | Supported |
| Get one goal | `GET /goal/{goal_id}` | none | Supported |
| Create goal | `POST /goal` | `goal_name`, `goal_target_amount`, optional `goal_description` | Supported |
| Edit goal | `PUT /goal/{goal_id}` | any of `goal_name`, `goal_description`, `goal_target_amount`, `goal_current_amount` | Supported |
| Add money to goal | `PATCH /goal/{goal_id}` | `amount_to_add` (whole number, 0 or more) | Supported |
| Delete goal | `DELETE /goal/{goal_id}` | none | Supported |
| Top goals for dashboard | `GET /goal?page_size=5` | n/a | Supported |

**Overview returns:** `total_goals_count`, `total_goals_completed`, `total_amount_saved`, `total_goal_amount`.

**List returns** `{goals: [{goal_id, goal_name}], has_more}`.

**Get one goal returns:** `goal_id`, `goal_name`, `goal_description`, `goal_target_amount`, `goal_current_amount`, `goal_remaining_amount`, `goal_percentage`, `is_goal_reached` (done state).

Things to know:
- Creating a goal with the same name (ignoring case and spaces) returns `{"status": "Goal already exists"}` with a 200. Show a "already exists" message.
- Renaming a goal to another goal's name returns 409.
- A goal's ID is made from its first name, so after a rename that first name stays taken until the goal is deleted.
- Edit changes only the fields sent. The saved amount can be set to 0 and the description to empty. The target must be above 0.
- Goal write operations return `{status: "success"}` (delete also returns `goal_id`).

---

## Summary: what is and isn't built

| Domain | Create | Read | Update | Delete |
|---|---|---|---|---|
| Auth | Yes (signup) | Yes (login) | No | No |
| Budgets | Yes | Yes (overview and list) | Limit only | Yes |
| Transactions | Yes | Yes (list) | **No** | **No** |
| Goals | Yes | Yes (overview and list) | Yes (edit and add money) | Yes |

## Known issues to design around

- No real authentication yet. Don't design for token expiry or "session expired" flows.
- A budget with transactions cannot be deleted until they are deleted or moved to another budget.
- Editing or deleting a transaction can answer 409 when another request changed it at the same moment; trying again works.
