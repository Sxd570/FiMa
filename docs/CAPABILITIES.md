# FiMa: what the backend can do today

Based on reading the backend code (main API, AI agent, MCP server) on 2026-12-28. Nothing was run for this document. The UI is not developed yet and is not covered.

## 1. Features

### Account
- Sign up with email, password and display name.
- Log in with email and password. Both return only a user ID.
- No profile view or edit, password change, password reset or account deletion.

### Transactions
- Add an expense or income.
- List them, newest first, in pages.
- Filter by date range, budget and type (income or expense). Filters can be combined.
- **No edit and no delete.** Both answer "not implemented".
- No text search, sorting by amount, fetching one transaction by ID, or totals.

### Budgets
- A budget is a named spending limit for one month.
- Create one, list a month's budgets, view one, change its limit, delete it.
- Get a month's overview.
- Name, month and description cannot be changed.
- No copy or rollover to the next month.
- A budget with any transaction on it cannot be deleted.
- The list returns only ID and name. Amounts need one request per budget.

### Savings goals
- Create, list, view, edit and delete goals.
- Add money to a goal.
- Set the saved amount directly, up or down.
- Get an overview of all goals.
- The list returns only ID and name. Amounts need one request per goal.

### Other
- AI chat (section 5).
- Endpoints to list and read past chats (they have nothing to show, see section 6).

## 2. Data captured

### User
- **Required:** email, password, display name.
- Password is stored hashed.
- Email format and password strength are not checked.

### Transaction
- **Required:** type (`income` or `expense`), note (1–255 characters), amount (whole number, 1 or more), date (`YYYY-MM-DD`).
- **Budget:** required for an expense, optional for income.
- Set by the system: ID.
- Not captured: time of day, merchant, category, payment method, account, currency, tags, when the entry was made.

### Budget
- **Required:** name (1–255 characters), month (`YYYY-MM`), limit (whole number, 0 or more).
- **Optional:** description. It is saved but never returned.
- Set by the system: ID, spent total, "limit reached" flag, "over limit" flag.
- One budget per name per month. Letter case is ignored.

### Savings goal
- **Required:** name (1–255 characters), target (whole number, 1 or more).
- **Optional:** description.
- Set by the system: ID, saved amount (starts at 0), "reached" flag.
- Names are unique per user.
- Not captured: deadline, start date, history of contributions, priority, linked budget.

### Largest amount
- 2,147,483,647 for any single amount.

## 3. Rules

### Budget spent
- "Spent" is a stored running total, not recalculated from transactions.
- Adding an expense adds its amount to the chosen budget.
- Income never changes it, even when filed under a budget.
- **The transaction date is ignored.** An expense dated in March on a May budget counts in May.
- So a month's budget spending can differ from the expenses dated in that month.

### Limits and flags
- **Near limit:** 90% or more spent, and not over. Exactly 100% counts as near.
- **Over limit:** spent is more than the limit.
- With a limit of 0, any spending is "over".
- Flags are updated when an expense is added or the limit is changed.
- Going over is allowed. Nothing is blocked.

### Budget figures
- Remaining = limit − spent. It can be negative.
- Percentage = spent ÷ limit × 100. Empty when the limit is 0.

### Goal progress
- Remaining = target − saved. It can be negative.
- Percentage = saved ÷ target × 100. It can exceed 100.
- Reached = saved is at least the target. It can flip back if saved drops or the target rises.
- "Add money" adds to the saved amount. Editing replaces it.
- Goal money is separate from transactions and budgets. No money moves.

### Edit and delete
- **Transaction edit or delete:** not possible, so a wrong entry stays and stays counted.
- **Budget limit edit:** flags are recalculated, spent is unchanged.
- **Budget delete:** only when no transaction uses it, including income.
- **Goal delete:** removes the goal and its saved amount for good.

## 4. Insights already produced

### Month budget overview
- Total of all limits.
- Total spent.
- Remaining (empty when the month has no budgets).
- Percentage spent (empty when the total limit is 0).
- Number of budgets near the limit.
- Number of budgets over the limit.

### Single budget
- Limit, spent, remaining, percentage, two flags.

### Goals overview (all time)
- Number of goals.
- Number reached.
- Total saved.
- Total of all targets.

### Single goal
- Saved, target, remaining, percentage, reached flag.

### Not produced
- No charts.
- No alerts or messages. "Near" and "over" are only flags and counts you have to ask for.
- No income totals, savings rate, net cash flow, trends or forecasts.

## 5. AI chat and MCP

### How the chat works
- You send a text question over a live connection and the reply streams back, with progress on tool use.
- A first agent handles small talk and passes money questions to an "analyst" agent.
- The analyst can get today's date and use every MCP tool below.
- It runs on a model served by LM Studio.

### What you can ask
- Spending over a period, by budget or by type.
- How budgets are doing, which are near or over, what is left.
- Goal progress.
- Patterns such as large entries or repeated spending. The model works these out itself from the raw list, so figures are not guaranteed.

### What it can change
- The analyst **can also write**: create budgets, goals and transactions, change limits and goals, add money, delete budgets and goals.
- The only guards are instructions in the prompts. No code enforces read-only or confirmation.

### What it cannot do
- **Remember earlier messages.** Each message starts fresh, so follow-ups like "and last month?" have no context.
- Edit or delete transactions.
- Draw charts or build screens.
- Save the conversation.

### MCP tools: read (7)

| Tool | Purpose |
|---|---|
| `get_budget_overview` | Totals and near/over counts for a month |
| `get_budgets` | A month's budgets (ID and name) |
| `get_budget_by_id` | One budget's figures and flags |
| `get_goals_overview` | Totals across all goals |
| `get_goals` | All goals (ID and name) |
| `get_goal_by_id` | One goal's progress |
| `get_transactions` | Transaction list with date, budget and type filters |

### MCP tools: write (8)

| Tool | Purpose |
|---|---|
| `create_budget` | New monthly budget |
| `edit_budget_limit` | Change a limit |
| `delete_budget` | Delete an unused budget |
| `create_goal` | New savings goal |
| `edit_goal` | Change name, description, target or saved amount |
| `add_amount_to_goal` | Add a contribution |
| `delete_goal` | Delete a goal |
| `create_transaction` | Record an expense or income under a budget |

### Where MCP differs from the API
- Amounts of 1 are rejected (must be greater than 1). Nothing can be set to 0.
- `create_transaction` always needs a budget, so income without one cannot be added.
- `create_budget` and `create_goal` require a description.
- Goal names are limited to 100 characters (API: 255).
- List tools return at most 100 per page (API: 1000).
- Fractions are accepted by the tool, then rejected by the API.

## 6. Limits and known bugs

### Security
- **No real authentication.** The API trusts whatever user ID is sent. The chat takes it from the web address.
- User IDs are derived from the email address by a method visible in the code, so knowing an email is enough to work out the ID.
- Login and signup write the plain-text password to the logs.
- Any website is allowed to call the API.

### Data accuracy
- Spent totals can drift from transactions: the total is saved first, and if saving the transaction then fails, the total stays raised.
- Sending the same transaction twice stores it twice.
- Transactions on the same date have no fixed order, so paging may repeat or skip rows.

### Partly built
- Transaction edit and delete: placeholders only.
- Chat history: can be listed and read, but **nothing ever saves it**.
- Two extra AI tools (code runner, screen generator) exist but are not connected.

### Other bugs and rough edges
- Deleting a budget while an expense is being added to it can give a server error.
- A budget total past the largest amount gives a server error.
- Creating a duplicate goal reports success at the web level, with the message "Goal already exists".
- Creating a goal does not return its ID.
- Goal names ignore spaces and case ("New Car" and "newcar" clash). A renamed goal's first name stays taken.
- The analyst's instructions describe paging settings the tools do not have, which may cause failed or partial reads.

## 7. Not supported

| Capability | Supported? | Notes |
|---|---|---|
| Transactions without a budget, including income | **Partly** | Income: yes, through the API, not through MCP or chat. Expenses: no. |
| Decimal amounts | **No** | 450.0 is accepted, 450.5 is rejected. |
| Account balances | **No** | No accounts of any kind. |
| Recurring bills, loans and debts | **No** | |
| Categories or merchants | **No** | A budget name is the only category, and it is per month. No merchant field, only the free-text note. |
| Comparison across months | **No** | No built-in feature. Any month or date range can be fetched and compared outside; budgets match across months by name only. |
| Notifications or scheduled jobs | **No** | Nothing runs unless someone asks. |
