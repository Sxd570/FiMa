# FiMa: API Guide for UI Design

Audience: UI designers. This describes what data each domain returns, what it means, and which operations are supported. (Penny AI chat is intentionally excluded for now.)

**Base URL:** `http://localhost:8000/api/v1`

## Conventions

- Identity: there is no token. Login/signup return a `user_id`, which goes in the URL of every other call.
- Amounts are numbers. Months are `YYYY-MM`. Dates are `YYYY-MM-DD`.
- Lists accept `limit` and `offset` (default limit 15) and return `has_more` (use for "Load more" / infinite scroll).
- Errors come in two shapes: `{"detail": "..."}` and `{"error_message": "..."}`. Show a generic message for either. Validation errors (422) return a list under `detail`.

| Status | Meaning |
|---|---|
| 400 | Bad input / invalid time period |
| 401 | Wrong password |
| 404 | User, budget, goal or transaction not found |
| 409 | Email already registered |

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
| Monthly overview | `GET /budget/{user_id}/overview?month=YYYY-MM` | `month` (required) | Supported |
| List budgets | `GET /budget/{user_id}/details?month=&limit=&offset=` | `month`, paging | Supported |
| Create budget | `POST /budget/{user_id}/create` | `budget_name`, `budget_month`, `budget_limit`, optional `description` | Supported |
| Edit limit | `PATCH /budget/{user_id}/edit_limit/{budget_id}` | `new_budget_limit` | Supported |
| Delete budget | `DELETE /budget/{user_id}/delete/{budget_id}` | none | Supported |
| Rename / change description / change month | n/a | n/a | Not supported (only the limit can be edited) |

**Overview returns** (summary card for the month):

| Field | Meaning |
|---|---|
| `budget_total_budget` | Sum of all limits |
| `budget_total_spent` | Sum spent |
| `budget_remaining_amount` | Total minus spent (`null` if no budgets) |
| `budget_percentage_spent` | % of total used (`null` if no budgets) |
| `budget_near_limit_count` | Budgets at 90% or more but not over |
| `budget_over_limit_count` | Budgets over their limit |
| `budget_date` | The month |

**List item returns:** `budget_id`, `budget_name`, `budget_allocated_amount`, `budget_spent_amount`, `budget_remaining_amount`, `budget_percentage_spent`, `budget_allocated_month`, `is_limit_reached` (90% or more: warning), `is_over_limit` (danger).

Design three visual states per budget: **normal**, **warning**, **over**. Lists are not guaranteed to be sorted, so sort in the UI. Create returns `{message, budget_id}`; edit and delete return `{message}`.

---

## 3. Transactions

An **income or expense** entry. Logging an expense automatically increases the linked budget's spent amount, which can flip it to warning or over.

| Operation | Endpoint | Input | Status |
|---|---|---|---|
| List transactions | `GET /transactions/{user_id}` | optional `limit`, `offset`, `from_date`, `to_date`, `budget_id` | Supported |
| Create transaction | `POST /transactions/{user_id}` | `transaction_type` (`expense` or `income`), `transaction_info`, `transaction_amount`, `transaction_date`, `budget_id` | Supported |
| Edit transaction | `PUT /transactions/{user_id}` | n/a | **Not implemented** (placeholder, does nothing) |
| Delete transaction | `DELETE /transactions/{user_id}` | n/a | **Not implemented** (placeholder, does nothing) |

**List item returns:** `transaction_id`, `budget_name` (category), `transaction_type`, `transaction_info` (description), `transaction_amount`, `transaction_date`. The list is newest first and includes `has_more`.

**Create returns:** `{message, transaction_id}`.

Things to know:
- Pick a budget for every transaction. An **expense needs a budget**. Transactions with no budget (including income) don't show up in the list.
- Don't design edit or delete for transactions yet.

---

## 4. Goals

A **savings goal** with a target and a running saved amount (for example "Laptop: 300 of 1,500").

| Operation | Endpoint | Input | Status |
|---|---|---|---|
| Overview | `GET /goals/overview/{user_id}` | none | Supported |
| List goals | `GET /goals/{user_id}?limit=&offset=` | paging | Supported |
| Create goal | `POST /goals/{user_id}` | `goal_name`, `goal_target_amount`, optional `goal_description` | Supported |
| Edit goal | `PUT /goals/{user_id}` | `goal_id` plus any of `goal_name`, `goal_description`, `goal_target_amount`, `goal_current_amount` | Supported |
| Add money to goal | `PATCH /goals/{user_id}` | `goal_id`, `amount_to_add` (whole number, 0 or more) | Supported |
| Delete goal | `DELETE /goals/{user_id}` | `goal_id` (in body) | Supported |
| Top goals for dashboard | `GET /goals/{user_id}?limit=5` | n/a | Supported (use this; the `/goals/dashboard/...` route needs a body on a GET and fails without one) |

**Overview returns:** `total_goals_count`, `total_goals_completed`, `total_amount_saved`, `total_goal_amount`.

**Goal item returns:** `goal_id`, `goal_name`, `goal_description`, `goal_target_amount`, `goal_current_amount`, `goal_remaining_amount`, `goal_percentage`, `is_goal_reached` (done state).

Things to know:
- Creating a goal with the same name (ignoring case and spaces) returns `{"status": "Goal already exists"}` with a 200. Show a "already exists" message.
- Edits ignore empty or zero values, so a field can't be cleared or set to 0 through edit.
- Goal write operations return `{status: "success"}` (delete also returns `goal_id`).

---

## 5. Reports (charts)

Both are `POST` with a JSON body.

| Operation | Endpoint | Input | Status |
|---|---|---|---|
| Income or expense trend | `POST /report/{user_id}/transaction/chart` | `time_period` (`week`, `month`, `year`), `transaction_type` (`income`, `expense`) | Supported |
| Spending by category | `POST /report/{user_id}/category/chart` | `time_period` | **Not working** (returns a server error) |

**Transaction chart returns** (shape depends on `time_period`):

- `week`: daily points for this week and last week (use for two compared series).
```json
{"time_period":"week","transaction_type":"expense","data":[
  {"date":"2026-11-10","total_amount":40.0,"period":"current"},
  {"date":"2026-11-03","total_amount":15.0,"period":"previous"}]}
```
- `month`: one total per month for this year and last year.
```json
{"data":[{"year":2026,"month":10,"total_amount":900.0}]}
```
- `year`: one total per year, all time.
```json
{"data":[{"year":2025,"total_amount":9000.0}]}
```

Days or months with no transactions are not returned, so the UI should fill gaps with zero.

Category chart (donut/pie of spend per category): intended shape is `{"data": {"Food": 123.4, ...}}`, but the endpoint is not working yet. Design it as a placeholder.

---

## Summary: what is and isn't built

| Domain | Create | Read | Update | Delete |
|---|---|---|---|---|
| Auth | Yes (signup) | Yes (login) | No | No |
| Budgets | Yes | Yes (overview and list) | Limit only | Yes |
| Transactions | Yes | Yes (list) | **No** | **No** |
| Goals | Yes | Yes (overview and list) | Yes (edit and add money) | Yes |
| Reports | n/a | Transaction chart yes, **category chart no** | n/a | n/a |

## Known issues to design around

- No real authentication yet. Don't design for token expiry or "session expired" flows.
- Transactions with no budget are hidden from the list.
- Transaction edit and delete, and the category chart, don't work yet.
