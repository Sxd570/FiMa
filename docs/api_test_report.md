# FiMa `api/api` test report

Date: 2026-12-28. Server: the running instance on port 8001. The first run used commit `89cc912`; the second used the fixed, uncommitted code. Plan: [api_test_plan.md](api_test_plan.md).

## Summary

First run, on the original code:
**718 cases run: 492 pass, 181 fail, 33 warnings, 12 not implemented.**

Second run, on the fixed code: 952 cases, 905 pass, 9 fail, 26 warnings, 12 not implemented. All 9 failures were one bug (invalid month accepted), fixed afterwards. Later changes are listed under "Changed after the second run started" and have not been run through the API.

Scope: the 17 budget, goal and transaction endpoints. Login and signup were not tested. Sub-agents made the calls and checked the database after writes. All crash cases ran last, against the same server.

Normal single requests with valid input mostly behaved correctly on the original code. The serious problems were these:

1. One failed write could take a whole module down for every user until the server was restarted.
2. Parallel requests corrupted data and could take the budget module down.
3. A failed or cross-user transaction request still saved a row.
4. Very little input was validated.

## Fixes applied

Applied on `master` and **not committed**.

| Finding | Fix |
|---|---|
| 1, 2, 4, 5 Shared session | Each database operation now opens and closes its own session. Read-then-write paths lock the row. Dropped connections are replaced (`pool_pre_ping`). |
| 3 Saved on failure, cross-user | The budget is checked for ownership before anything is saved. The list join also matches the user. |
| 6 Error leaks | 500 returns a generic message and carries `Access-Control-Allow-Origin`. 422 no longer echoes the input. |
| 7, 9 Validation | Whole amounts within range (`true` is rejected), real dates and months, `income`/`expense` only, non-blank names with length limits and no control characters. Duplicate budgets give 409. One over-limit rule. |
| 8 Goals | Description is optional, 0 and empty edits apply, no two goals can share a name. A renamed goal's first name stays taken, because the goal ID is made from it. |
| 10 Other | Paging has upper limits, income without a budget is listed, `PUT`/`DELETE` transaction return 501. |

A budget that has transaction entries cannot be deleted (409, with a message saying so). This was confirmed as the wanted behaviour.

The API does not cap a budget's `spent` total, by design. A total past 2147483647 is rejected by the database: the response is a 500 and nothing is stored.

### Changed after the second run started

These are **not confirmed through the API**. They were checked by calling the code directly, and need a server restart.

| Change | Why |
|---|---|
| Invalid `month` on `GET /budget` and `GET /budget/overview` now gives 422 | The second run found the first fix did not work (B-L3c-g, B-O2c-f) |
| C1 control characters are rejected in names | Found by the second run |
| Goal IDs are built from user and name only, with no timestamp | Requested |
| The global exception handler is restored, with a validation handler added beside it | Requested |
| `name_utils.py` is removed; duplicate names are compared directly in the database | Requested |
| The cap on a budget's `spent` total is removed | Requested |
| New wording when a budget with transactions cannot be deleted | Requested |
| Transaction create updates the budget, then saves the transaction, each in its own commit like the other endpoints. If saving fails after the budget update, `spent` stays raised | Requested |

### Choices to check

| Choice | Alternative |
|---|---|
| Fractions such as 10.5 are rejected | Store decimals (needs a schema migration) |
| Transaction edit and delete return 501 | Build them |
| Goal target 0 and transaction amount 0 are rejected; budget limit 0 is still allowed | Reject or allow all three |
| Duplicate names ignore case. The database also ignores accents, so `Cafe` and `Café` are the same name | A different column collation |
| `page_size` is capped at 1000 | Another cap |
| An empty `from_date` or `to_date` is now a 422; it used to be ignored | Ignore empty values again |

The API does not cap a budget's `spent` total, by design. A total past 2147483647 is rejected by the database: the response is a 500 and nothing is stored.

A budget that has transaction entries cannot be deleted (409, with a message saying so). This is the wanted behaviour.

### Left as they were

- A repeated identical transaction is stored twice. A connection lost during a commit returns 500 although the row was saved, so a retry would record it twice (C7b). An idempotency key would address both.
- Transaction dates outside the budget's month are accepted.
- Goal create returns no `goal_id`; budget `description` is never returned.
- A name made only of zero-width spaces, and the month `0000-01`, are accepted.
- CORS allows any origin with credentials; `X-Correlation-ID` is not readable by browser code.
- The MCP server is unchanged. Its transaction tool text is now out of date (income without a budget is listed; fractions are rejected, not stored as whole numbers), its delete tool does not mention the refusal, and it forwards empty date strings.
- Budget and goal routes run one at a time in a single process, so parallel safety across several workers was not tested.

Login and signup share the changed session helper. They were not API tested; a direct signup and 25 logins worked.

### Your existing data

The old bugs may have left 6 transactions with no budget (they now appear in the list) and 1 budget whose `spent` differs from the sum of its expenses. Neither was changed.

## Results after the fixes

The second run repeated every case and added new ones: **952 cases, 905 pass, 9 fail, 26 warnings, 12 not implemented.** All 9 failures are the invalid-month bug, fixed afterwards.

| Endpoint | Before: cases | Before: fail | After: cases | After: pass | After: fail | After: warn | After: not impl. |
|---|--:|--:|--:|--:|--:|--:|--:|
| `GET /budget/overview` | 18 | 5 | 21 | 17 | 4 | 0 | 0 |
| `GET /budget` | 45 | 9 | 49 | 44 | 5 | 0 | 0 |
| `GET /budget/{id}` | 27 | 1 | 34 | 32 | 0 | 2 | 0 |
| `POST /budget` | 70 | 26 | 113 | 111 | 0 | 2 | 0 |
| `PATCH /budget/{id}` | 32 | 6 | 45 | 45 | 0 | 0 | 0 |
| `DELETE /budget/{id}` | 9 | 0 | 14 | 14 | 0 | 0 | 0 |
| `GET /goal/overview` | 15 | 0 | 16 | 16 | 0 | 0 | 0 |
| `GET /goal` | 41 | 4 | 45 | 45 | 0 | 0 | 0 |
| `GET /goal/{id}` | 21 | 0 | 22 | 20 | 0 | 2 | 0 |
| `POST /goal` | 58 | 14 | 84 | 81 | 0 | 3 | 0 |
| `PUT /goal/{id}` | 48 | 15 | 73 | 72 | 0 | 1 | 0 |
| `PATCH /goal/{id}` | 36 | 1 | 47 | 46 | 0 | 1 | 0 |
| `DELETE /goal/{id}` | 8 | 0 | 9 | 9 | 0 | 0 | 0 |
| `GET /transaction` | 78 | 14 | 87 | 85 | 0 | 2 | 0 |
| `POST /transaction` | 119 | 66 | 176 | 169 | 0 | 7 | 0 |
| `PUT /transaction/{id}` | 16 | 0 | 16 | 10 | 0 | 0 | 6 |
| `DELETE /transaction/{id}` | 15 | 0 | 15 | 9 | 0 | 0 | 6 |
| Cross-cutting (routing, CORS, stale reads, outages) | 62 | 20 | 86 | 80 | 0 | 6 | 0 |

### Cases not passing after the fixes

| ID | Verdict | Severity | Case | HTTP |
|---|---|---|---|--:|
| B-L3c | FAIL | low | Invalid month 'abc' | 200 |
| B-L3d | FAIL | low | Invalid month '2026-13' | 200 |
| B-L3e | FAIL | low | Invalid month '' | 200 |
| B-L3f | FAIL | low | Invalid month '2026-1' | 200 |
| B-L3g | FAIL | low | Invalid month '2026-01-01' | 200 |
| B-O2c | FAIL | low | Invalid month 'abc' | 200 |
| B-O2d | FAIL | low | Invalid month '2026-13' | 200 |
| B-O2e | FAIL | low | Invalid month '' | 200 |
| B-O2f | FAIL | low | Invalid month '2026-10-01' | 200 |
| T-C6j | WARN | medium | transaction_date outside the budget month (budget is 2026-12) | 200 |
| T-C8 | WARN | medium | Identical request sent twice | 200 |
| B-C1c | WARN | low | Stored description can be read back | 200 |
| B-C4q | WARN | low | Name is a single zero-width space (looks blank) | 200 |
| B-C5l | WARN | low | Year 0000 | 200 |
| B-G2b | WARN | low | Limit 0 with spend 50 | 200 |
| C1c | WARN | low | X-Correlation-ID readable by browser JS | 200 |
| C1d | WARN | low | Arbitrary origin with credentials | 200 |
| C1e | WARN | low | X-Correlation-ID on the preflight response (present before the fix) | - |
| C7b | WARN | low | Drop connections while writes are in flight | - |
| C7b-repro | WARN | low | Trace a 500-but-stored write under a connection drop | - |
| G-A2o | WARN | low | Numeric string '5' | 200 |
| G-C1b | WARN | low | Create response lets caller learn the new goal ID | 200 |
| G-G1f | WARN | low | Over-target remaining amount | 200 |
| G-G1h | WARN | low | Percentage precision | 200 |
| G-N3a | WARN | low | C1 control character U+0080 in name | 200 |
| G-N3b | WARN | low | Name of only a zero-width space U+200B | 200 |
| G-U1m | WARN | low | Only unknown/misspelled fields | 200 |
| T-C1i | WARN | low | Expense on a limit-0 budget: flags | 200 |
| T-C3p | WARN | low | Another user's budget_id can be computed from user ID, name and month | - |
| T-C6k | WARN | low | transaction_date far in the future | 200 |
| T-C7z5 | WARN | low | Only zero-width spaces (renders blank) | 200 |
| T-C7z6 | WARN | low | C1 control characters U+0085 / U+009F inside the note | 200 |
| T-L1h | WARN | low | Same-date rows have a defined tie-break | - |
| T-MCP | WARN | low | MCP tool text still matches the API after the change (code reading only; MCP server not run) | - |
| X6-long | WARN | low | 8000-character X-Correlation-ID | 200 |

## Results by endpoint (before any fix)

Counts are test cases, not distinct bugs: one root cause can fail many cases.

| Endpoint | Cases | Pass | Fail | Warn | Not impl. | Worst | Main result |
|---|--:|--:|--:|--:|--:|---|---|
| `GET /budget/overview` | 18 | 12 | 5 | 1 | 0 | medium | Invalid month returns 200; `remaining` is null when all limits are 0 |
| `GET /budget` | 45 | 35 | 9 | 1 | 0 | medium | Huge `page_number`/`page_size` gives 500 with SQL; invalid month returns 200 |
| `GET /budget/{id}` | 27 | 24 | 1 | 2 | 0 | medium | Values correct for normal data |
| `POST /budget` | 70 | 41 | 26 | 3 | 0 | medium | Blank names, invalid months, negative and decimal limits accepted; case variants duplicate |
| `PATCH /budget/{id}` | 32 | 25 | 6 | 1 | 0 | medium | Negative and decimal limits accepted; over-limit rule differs from the expense path |
| `DELETE /budget/{id}` | 9 | 9 | 0 | 0 | 0 | - | Plain delete works; deleting a budget with transactions was not run |
| `GET /goal/overview` | 15 | 15 | 0 | 0 | 0 | - | Totals correct for normal data |
| `GET /goal` | 41 | 36 | 4 | 1 | 0 | medium | Huge paging values give 500 with SQL |
| `GET /goal/{id}` | 21 | 19 | 0 | 2 | 0 | - | Values correct for normal data |
| `POST /goal` | 58 | 36 | 14 | 8 | 0 | high | Fails without `goal_description`; blank names, 0, negative and decimal targets accepted; one 256-char name took down all goal endpoints |
| `PUT /goal/{id}` | 48 | 32 | 15 | 1 | 0 | high | Saved amount cannot be reset to 0; rename breaks name uniqueness |
| `PATCH /goal/{id}` | 36 | 32 | 1 | 3 | 0 | low | Adds correctly, including 30 in parallel |
| `DELETE /goal/{id}` | 8 | 8 | 0 | 0 | 0 | - | Works |
| `GET /transaction` | 78 | 61 | 14 | 3 | 0 | critical | Stale after outside changes; bad dates give wrong results; hides rows with no budget |
| `POST /transaction` | 119 | 48 | 66 | 5 | 0 | critical | Saves rows on failed requests; no type, date or amount checks; fails badly under parallel load |
| `PUT /transaction/{id}` | 16 | 10 | 0 | 0 | 6 | - | Not implemented, but returns 200 |
| `DELETE /transaction/{id}` | 15 | 9 | 0 | 0 | 6 | - | Not implemented, but returns 200 |
| Cross-cutting (routing, CORS, stale reads, outages) | 62 | 40 | 20 | 2 | 0 | critical | See findings 1, 2, 4, 5, 6 |

## Findings

Ranked by impact. Paths are under `api/api`. Line numbers refer to the code before any fix.

### 1. One failed write takes a module down (critical)
Creating one goal with a 256-character name returned 500. After that all 7 goal endpoints returned 500 for every user.
**Cause:** each module shares one SQLAlchemy session (`shared/Utility/db_base.py`) and most write paths never roll back (`domain/database/budget.py`, `goals.py`).
**Cases:** G-C3-256, G-C3-after.

### 2. Parallel requests corrupt data (critical)
- 30 parallel expenses: 9 returned 200 and 21 returned 500. Some of the failed ones were saved anyway, a few only after a later request committed them. Budget `spent` ended at 454 while its transactions summed to 531.
- 80 mixed parallel requests: 57 returned 500, and all 6 budget endpoints then stayed down.
- 30 parallel goal adds were correct, because goal routes happen to run one at a time.

**Cause:** transaction routes run in worker threads and use the same shared sessions.
**Cases:** C4, C4-ghost, C5a, C5a-after.

### 3. Failed and cross-user transactions are still saved (critical)
- An expense with no `budget_id` returns 400, but a hidden row is stored. Each retry adds another.
- An expense against another user's `budget_id` returns 404, but the row is stored and the caller then sees the other user's budget name.
- Income against another user's budget returns 200 and does the same.
- A `budget_id` with a trailing space returns 404, but the row is stored and `spent` is not updated.

The other user's totals are not changed. There is no real authentication yet, so anyone who knows a user ID can already act as that user. This ownership bug still needs fixing before authentication is added.
**Cause:** the row is committed before the budget is checked (`domain/use_cases/transaction.py:121-139`), and the list join ignores the budget's owner (`domain/database/transaction.py:71-72`).
**Cases:** T-C2a to c, T-C3g, T-C3l, T-C3m, T-C3n.

### 4. Stale reads and lost updates (high)
A change made directly in the database is not visible to the server. Its next write can then overwrite it: `spent` was set to 500, a 10 expense was posted, and the result was 110 instead of 510. This needs something other than this process to write to the database, such as a manual fix or a second worker.
**Cause:** reads never end the database transaction, and totals are added up in Python.
**Cases:** C6-*.

### 5. A dropped database connection is not recovered (high)
After the server's connections were killed, every read returned 500. It recovered only when a transaction create happened to roll back the transaction session. A MySQL restart or idle timeout can cause this.
**Case:** C7.

### 6. Error responses leak internals (high)
500 bodies contain the SQL statement, its parameters (including user IDs), table names and the driver. They also lack CORS headers, so a browser app cannot read them. 400 bodies can contain internal model names.
**Cause:** `api_definitions/api_server.py:51-59` returns `str(exc)`.
**Cases:** C1-500, C3-400, C3-500, T-C3a, G-L2o and others.

### 7. Transaction input is not validated (high)
- `transaction_type` accepts anything. `Expense` or `expense ` is stored but never counted against the budget.
- Negative amounts lower `spent`. Decimals are silently rounded, so `spent` drifts from the sum of the rows.
- Dates such as `abc` or `2026-13-45` are accepted and counted. Bad `from_date`/`to_date` filters return 200 with wrong results.
- Unknown or malformed `budget_id`, oversize amounts and over-length text give 500 instead of 4xx.

### 8. Goal behaviour is wrong (high)
- Creating a goal without `goal_description`, which is documented as optional, returns 400.
- Editing the saved amount or target to 0, or the description to empty, returns "success" and changes nothing.
- After renaming a goal, the old name is still "taken" and the new name can be created twice.
- Target 0 or negative is accepted, and a target of 0 counts as completed in the overview.

### 9. Budget input and rules (medium)
- Blank names, months such as `2026-13` or `abc`, and negative limits are accepted. Decimals are silently rounded.
- `Groceries`, `groceries` and `Groceries ` can all exist in one month.
- At spent equal to limit, editing the limit marks the budget over, but an expense does not.
- When all limits are 0, the overview `remaining` is null even if money was spent.

### 10. Other (medium)
- Huge `page_number` or `page_size` gives 500 on all three list endpoints.
- Income with no budget returns 200 but never appears in the list. The API guide documents this.
- `PUT` and `DELETE /transaction/{id}` are placeholders that return 200 `null`, even for IDs that don't exist.

## Not run on the unfixed code

Once the budget and goal modules were broken, duplicate budgets, deleting a budget with transactions, over-length and overflow inputs, and creates for unknown users could not be tested without a restart. They were all run on the fixed code and passed.

## Seen outside the test scope (from reading code, not tested)

- The login and signup routes log the request, including the plain-text password.
- The SQL files in `repo/db/tables` do not match the Alembic migration or the live schema.

## Every case from the first run, by endpoint

### `GET /budget/overview`

| ID | Verdict | Severity | Case | HTTP | Evidence |
|---|---|---|---|--:|---|
| B-O2b | FAIL | medium | All limits 0 with spend 40 | 200 | remaining=None pct=None (remaining should be -40; use_cases/budget.py:69-73 treats total 0 as no budgets) |
| B-O2c | FAIL | low | Invalid month 'abc' | 200 | 200 and echoes budget_date='abc' |
| B-O2d | FAIL | low | Invalid month '2026-13' | 200 | 200 and echoes budget_date='2026-13' |
| B-O2e | FAIL | low | Invalid month '' | 200 | 200 and echoes budget_date='' |
| B-O2f | FAIL | low | Invalid month '2026-10-01' | 200 | 200 and echoes budget_date='2026-10-01' |
| B-O2a | WARN | low | All limits 0, no spend (budgets exist) | 200 | remaining is null although budgets exist; guide says null only if there are no budgets (use_cases/budget.py:69-73) |

<details><summary>12 passing cases</summary>

| ID | Case | HTTP |
|---|---|--:|
| X1-ov | X-User-ID missing | 422 |
| X2-ov | X-User-ID not a UUID (5 variants) | 422 |
| X3-ov | Valid UUID, no such user | 200 |
| X6-ov | Correlation ID generated when absent, echoed when sent (200) | 200 |
| B-O1a | Mixed budgets at 0/89/90/99/100/101% | 200 |
| B-O1b | Month with no budgets | 200 |
| B-O1c | Isolation: other user's overview for the same month | 200 |
| B-O1d | Total spent above total budget | 200 |
| B-O1e | Sum of two int-max limits | 200 |
| B-O2g | month missing | 422 |
| B-O2h | SQL injection in month | 200 |
| B-U1j | Overview reflects an edited limit immediately | 200 |

</details>

### `GET /budget`

| ID | Verdict | Severity | Case | HTTP | Evidence |
|---|---|---|---|--:|---|
| B-C5k | FAIL | medium | Budget saved as month '2026-1' is visible when listing 2026-01 | 200 | 2026-01 list={"budgets":[],"has_more":false} ; 2026-1 list={"budgets":[{"budget_id":"1d8e559c-9578-5d2f-b5b8-5b7dd1d227d1","budget_name":"Monthd"}],"has_more":false} |
| B-L2m | FAIL | medium | Huge paging value page_number=1e+19 | 500 | 500 leaks SQL/driver internals=True; x-correlation-id present=True; follow-up overview=200 |
| B-L2n | FAIL | medium | Huge paging value page_size=1e+20 | 500 | 500 leaks SQL/driver internals=True; x-correlation-id present=True; follow-up overview=200 |
| B-L2o | FAIL | medium | Huge paging value page_number=1e+30 | 500 | 500 leaks SQL/driver internals=True; x-correlation-id present=True; follow-up overview=200 |
| B-L3c | FAIL | low | Invalid month 'abc' | 200 | month is not validated; returns 200 with an empty list, so a caller's typo looks like 'no budgets' |
| B-L3d | FAIL | low | Invalid month '2026-13' | 200 | month is not validated; returns 200 with an empty list, so a caller's typo looks like 'no budgets' |
| B-L3e | FAIL | low | Invalid month '' | 200 | month is not validated; returns 200 with an empty list, so a caller's typo looks like 'no budgets' |
| B-L3f | FAIL | low | Invalid month '2026-1' | 200 | month is not validated; returns 200 with an empty list, so a caller's typo looks like 'no budgets' |
| B-L3g | FAIL | low | Invalid month '2026-01-01' | 200 | month is not validated; returns 200 with an empty list, so a caller's typo looks like 'no budgets' |
| B-L2i2 | WARN | low | A maximum page_size is enforced | 200 | no le= limit on page_size (endpoints/budget.py:74) |

<details><summary>35 passing cases</summary>

| ID | Case | HTTP |
|---|---|--:|
| X1-ls | X-User-ID missing | 422 |
| X2-ls | X-User-ID not a UUID (5 variants) | 422 |
| X3-ls | Valid UUID, no such user | 200 |
| X6-ls | Correlation ID generated when absent, echoed when sent (200) | 200 |
| B-L1a | Default page of 11 budgets | 200 |
| B-L1b | List items carry only budget_id and budget_name, ids correct | 200 |
| B-L1c | Last page (page 2, default size) | 200 |
| B-L1d | Past-end page | 200 |
| B-L1e | page_size=10 with 11 budgets (N-1, N, N+1) | 200 |
| B-L1f | page_size=11 with 11 budgets (N-1, N, N+1) | 200 |
| B-L1g | page_size=12 with 11 budgets (N-1, N, N+1) | 200 |
| B-L1h | Exactly 10 budgets with default page size | 200 |
| B-L1i | Walk all pages of month 2026-01 with page_size=3 | 200 |
| B-L1j | Walk all pages of month 2026-01 with page_size=1 | 200 |
| B-L1k | Walk all pages of month 2026-03 with page_size=1 (names tie case-insensitively) | 200 |
| B-L1l | Walk all pages of month 2026-03 with page_size=2 (names tie case-insensitively) | 200 |
| B-L2a | Bad paging value {'page_number': 0} | 422 |
| B-L2b | Bad paging value {'page_number': -1} | 422 |
| B-L2c | Bad paging value {'page_size': 0} | 422 |
| B-L2d | Bad paging value {'page_size': -5} | 422 |
| B-L2e | Bad paging value {'page_number': 'abc'} | 422 |
| B-L2f | Bad paging value {'page_size': '1.5'} | 422 |
| B-L2g | Empty paging value {'page_number': ''} | 422 |
| B-L2h | Empty paging value {'page_size': ''} | 422 |
| B-L2i | page_size=1,000,000 | 200 |
| B-L2j | page_number=1,000,000 | 200 |
| B-L3a | month missing | 422 |
| B-L3b | Valid month with no budgets | 200 |
| B-L3h | SQL injection in month | 200 |
| B-L3i | Wildcard in month | 200 |
| B-L3j | Isolation: each user sees only own budgets for the same month | 200 |
| B-D1e | List and overview no longer include the deleted budget | 200 |
| B-L2k | Huge paging value page_number=1e+18 | 200 |
| B-L2l | Huge paging value page_size=1e+18 | 200 |
| B-L2p | Huge paging value page_number=2, page_size=1e+19 | 200 |

</details>

### `GET /budget/{id}`

| ID | Verdict | Severity | Case | HTTP | Evidence |
|---|---|---|---|--:|---|
| B-G2c | FAIL | medium | Read a negative-limit budget | 200 | allocated=-100.0 remaining=-100.0 pct=-0.0 flags=False/False \| same root cause as B-C6b/c (no lower bound). Also observed: budgets of +100 and -100 in one month give overview total 0 and remaining nu… |
| B-C1c | WARN | low | Stored description can be read back | 200 | description is stored but neither GET /budget/{id} nor GET /budget returns it (write-only field) |
| B-G2b | WARN | low | Limit 0 with spend 50 | 200 | is_limit_reached=False while is_over_limit=True, pct=None (database/budget.py:450: reached requires allocated > 0; use_cases/budget.py:157: pct None) |

<details><summary>24 passing cases</summary>

| ID | Case | HTTP |
|---|---|--:|
| X1-get | X-User-ID missing | 422 |
| X2-get | X-User-ID not a UUID (5 variants) | 422 |
| X3-get | Valid UUID, no such user, reading A's budget id | 404 |
| X4-get | Other user reads A's budget | 404 |
| X5a-get | Malformed path ID (4 variants) | 422 |
| X5b-get | Unknown but well-formed ID | 404 |
| X5c-get | Own budget ID in upper case | 200 |
| X6-get | Correlation ID generated when absent, echoed when sent (200) | 200 |
| X6-err | Correlation ID on 404 and 422 | 404 |
| B-C1d | Read back a newly created budget | 200 |
| B-G1a | Spend at 0% | 200 |
| B-G1b | Spend at 89% | 200 |
| B-G1c | Spend at 90% | 200 |
| B-G1d | Spend at 99% | 200 |
| B-G1e | Spend at exactly 100% | 200 |
| B-G1f | Spend at 101% | 200 |
| B-G1g | Two expenses accumulate to 89.9% | 200 |
| B-G1h | One more expense reaches exactly 90% | 200 |
| B-G1i | Another expense goes over | 200 |
| B-G1j | Non-terminating percentage (1 of 3) | 200 |
| B-G2a | Limit 0, no spend | 200 |
| B-D1b | Read after delete | 404 |
| T-C1b | Budget API shows the expense | 200 |
| T-C5z3 | Budget with spent = INT max reads back correctly | 200 |

</details>

### `POST /budget`

| ID | Verdict | Severity | Case | HTTP | Evidence |
|---|---|---|---|--:|---|
| B-C3b | FAIL | medium | Variant of existing name in same month: lower case 'groceries' | 200 | accepted as a separate budget; generate_budget_id hashes the raw name (goals strip spaces and lower-case) |
| B-C3c | FAIL | medium | Variant of existing name in same month: upper case 'GROCERIES' | 200 | accepted as a separate budget; generate_budget_id hashes the raw name (goals strip spaces and lower-case) |
| B-C3d | FAIL | medium | Variant of existing name in same month: trailing space 'Groceries ' | 200 | accepted as a separate budget; generate_budget_id hashes the raw name (goals strip spaces and lower-case) |
| B-C3e | FAIL | medium | Variant of existing name in same month: leading space ' Groceries' | 200 | accepted as a separate budget; generate_budget_id hashes the raw name (goals strip spaces and lower-case) |
| B-C3f | FAIL | medium | Variant of existing name in same month: space inside 'Gro ceries' | 200 | accepted as a separate budget; generate_budget_id hashes the raw name (goals strip spaces and lower-case) |
| B-C4a | FAIL | medium | Name is empty string | 200 | rows added=1 |
| B-C4b | FAIL | medium | Name is only spaces | 200 | rows added=1 |
| B-C4b2 | FAIL | medium | Name is only tab/newline | 200 | rows added=1 |
| B-C5a | FAIL | medium | Invalid month '2026-13' | 200 | stored budget_allocated_month='2026-13' |
| B-C5b | FAIL | medium | Invalid month '2026-00' | 200 | stored budget_allocated_month='2026-00' |
| B-C5c | FAIL | medium | Invalid month 'abc' | 200 | stored budget_allocated_month='abc' |
| B-C5d | FAIL | medium | Invalid month '2026-1' | 200 | stored budget_allocated_month='2026-1' |
| B-C5e | FAIL | medium | Invalid month '' | 200 | stored budget_allocated_month='' |
| B-C5f | FAIL | medium | Invalid month '2026/12' | 200 | stored budget_allocated_month='2026/12' |
| B-C5g | FAIL | medium | Invalid month '12-2026' | 200 | stored budget_allocated_month='12-2026' |
| B-C5h | FAIL | medium | Invalid month '       ' | 200 | stored budget_allocated_month='       ' |
| B-C5i | FAIL | medium | Invalid month '0000-00' | 200 | stored budget_allocated_month='0000-00' |
| B-C5j | FAIL | medium | Invalid month '2026-1 ' | 200 | stored budget_allocated_month='2026-1 ' |
| B-C6b | FAIL | medium | Limit -1 | 200 | status=200 stored=-1 |
| B-C6c | FAIL | medium | Limit -500 | 200 | status=200 stored=-500 |
| B-C6d | FAIL | medium | Limit 10.5 | 200 | status=200 stored=10 GET allocated=10.0 |
| B-C6e | FAIL | medium | Limit 11.5 | 200 | status=200 stored=12 GET allocated=12.0 |
| B-C6f | FAIL | medium | Limit 99.99 | 200 | status=200 stored=100 GET allocated=100.0 |
| B-C6g | FAIL | medium | Limit 0.4 | 200 | status=200 stored=0 GET allocated=0.0 |
| B-C6q | FAIL | medium | Negative numeric string '-5' | 200 | status=200 stored=-5 |
| B-C3g | FAIL | low | Visually identical name (precomposed vs combining accent) in same month | 200 | list now shows: {"budgets":[{"budget_id":"02c2d2e4-84b7-510d-80e9-8f7cd0ddd96b","budget_name":"Café"},{"budget_id":"5569f2a7-568a-5832-bff8-94a2320230a3","budget_name":"Café"}],"has_more":false} |
| B-C4k | WARN | low | Name with newline and NUL control characters | 200 | control characters accepted and stored as-is |
| B-C6a | WARN | low | Limit 0 | 200 | status=200 stored=0 (0 limit accepted) |
| B-C6l | WARN | low | Boolean true | 200 | status=200 stored=1 (boolean coerced to 1) |

<details><summary>41 passing cases</summary>

| ID | Case | HTTP |
|---|---|--:|
| X1-post | X-User-ID missing | 422 |
| X2-post | X-User-ID not a UUID (5 variants) | 422 |
| X6-post | Correlation ID echoed on create (200) | 200 |
| B-C1a | Create with description | 200 |
| B-C1b | Create without description | 200 |
| B-C3a | Same name, different month | 200 |
| B-C4c | Name of exactly 255 chars | 200 |
| B-C4d | Name of 255 4-byte emoji | 200 |
| B-C4e | Unicode name (emoji, CJK, RTL, accents) | 200 |
| B-C4f | SQL-like name | 200 |
| B-C4g | HTML/script name (stored literally, frontend must escape) | 200 |
| B-C4h | Format-string characters in name | 200 |
| B-C4i | Description of exactly 255 chars | 200 |
| B-C4j | SQL-like and unicode description | 200 |
| B-C6h | Numeric string '500' | 200 |
| B-C6i | Exponent string '1e3' | 200 |
| B-C6j | Non-numeric string | 422 |
| B-C6k | null | 422 |
| B-C6m | Array | 422 |
| B-C6n | Object | 422 |
| B-C6o | Empty string | 422 |
| B-C6p | Int max 2147483647 | 200 |
| B-C7a1 | Missing field budget_name | 422 |
| B-C7a2 | Missing field budget_month | 422 |
| B-C7a3 | Missing field budget_limit | 422 |
| B-C7b | empty body | 422 |
| B-C7c | non-JSON body | 422 |
| B-C7c2 | truncated JSON | 422 |
| B-C7d | JSON array body | 422 |
| B-C7d2 | form-encoded body | 422 |
| B-C7d3 | invalid UTF-8 bytes | 400 |
| B-C7f1 | Wrong type budget_name=123 | 422 |
| B-C7f2 | Wrong type budget_month=202609 | 422 |
| B-C7f3 | Wrong type description=5 | 422 |
| B-C7f4 | Wrong type budget_name=None | 422 |
| B-C7f5 | Wrong type budget_month=None | 422 |
| B-C7f6 | Wrong type budget_name=['a'] | 422 |
| B-C7e | Extra fields incl. spent, flags, user_id, budget_id (mass assignment) | 200 |
| B-C7g | description explicitly null | 200 |
| B-C7h | description empty string | 200 |
| B-D3a | Recreate same name and month after delete | 200 |

</details>

### `PATCH /budget/{id}`

| ID | Verdict | Severity | Case | HTTP | Evidence |
|---|---|---|---|--:|---|
| B-U1d | FAIL | medium | Set limit equal to spent (90); expense-path rule is over only when spent > limit | 200 | db(limit,spent,reached,over)=(90, 90, True, True) |
| B-U1h | FAIL | medium | Edit limit to 0 on a budget with no spend | 200 | db(limit,spent,reached,over)=(0, 0, True, True): an untouched budget is reported as warning AND over limit |
| B-U1i | FAIL | medium | limit 100 / spent 100 gives the same flags and overview counts via expense and via edit | 200 | expense path state=(100, 100, True, False) near/over=1/0; edit path state=(100, 100, True, True) near/over=0/1 (database/budget.py:318 uses >=, :455 uses >) |
| B-U2a | FAIL | medium | Negative limit -50 | 200 | db(limit,spent,reached,over)=(-50, 10, True, True) |
| B-U2b | FAIL | medium | Decimal limit 10.5 | 200 | stored=10 |
| B-U2c | FAIL | medium | Decimal 100.4 with spent 90: stored limit and flags agree | 200 | stored limit=100 spent=90 reached=False pct=90.0: flags computed from unrounded 100.4, amount stored rounded (database/budget.py:311-318) |
| B-U2p | WARN | low | Boolean true as limit | 200 | stored=1 (boolean coerced to 1) |

<details><summary>25 passing cases</summary>

| ID | Case | HTTP |
|---|---|--:|
| X1-patch | X-User-ID missing | 422 |
| X2-patch | X-User-ID not a UUID (5 variants) | 422 |
| X4-patch | Other user edits A's budget | 404 |
| X5a-patch | Malformed path ID (4 variants) | 422 |
| X5b-patch | Unknown but well-formed ID | 404 |
| X6-patch | Correlation ID generated when absent, echoed when sent (200) | 200 |
| B-U1a | Raise limit 100 -> 200 (spent 90) | 200 |
| B-U1b | Lower limit to 95 (spent 90 = 94.7%) | 200 |
| B-U1c | Lower below spent (50 &lt; 90) | 200 |
| B-U1e | Set limit so spent is exactly 90% (100) | 200 |
| B-U1f | Set limit so spent is just under 90% (101) | 200 |
| B-U1g | Same value again (no-op) | 200 |
| B-U2d | Numeric string '300' | 200 |
| B-U2e | Invalid body: non-numeric 'abc' | 422 |
| B-U2f | Invalid body: null | 422 |
| B-U2g | Invalid body: empty object | 422 |
| B-U2h | Invalid body: wrong field name budget_limit | 422 |
| B-U2i | Invalid body: no body | 422 |
| B-U2j | Invalid body: non-JSON body | 422 |
| B-U2k | Invalid body: array body | 422 |
| B-U2l | Invalid body: array value | 422 |
| B-U2m | Invalid body: empty string value | 422 |
| B-U2n | Extra fields (name, spent, month, user_id, flags) alongside new limit | 200 |
| B-U2o | Int max 2147483647 | 200 |
| B-D1d | Edit a deleted budget | 404 |

</details>

### `DELETE /budget/{id}`

<details><summary>9 passing cases</summary>

| ID | Case | HTTP |
|---|---|--:|
| X1-del | X-User-ID missing | 422 |
| X2-del | X-User-ID not a UUID (5 variants) | 422 |
| X4-del | Other user deletes A's budget | 404 |
| X5a-del | Malformed path ID (4 variants) | 422 |
| X5b-del | Unknown but well-formed ID | 404 |
| X6-del | Correlation ID echoed on delete (200) | 200 |
| B-D1a | Delete own budget without transactions | 200 |
| B-D1c | Delete again | 404 |
| B-D3b | Delete the recreated budget | 200 |

</details>

### `GET /goal/overview`

<details><summary>15 passing cases</summary>

| ID | Case | HTTP |
|---|---|--:|
| G-X1a | X-User-ID missing | 422 |
| G-X2a | X-User-ID not a UUID | 422 |
| G-X2h | X-User-ID empty string | 422 |
| G-X3a | Valid UUID, no such user | 200 |
| G-X4f | User B overview does not include A's goals | 200 |
| G-X6a | Correlation ID generated when absent | 200 |
| G-X6b | Generated correlation ID differs per request | 200 |
| G-O1a | User with no goals | 200 |
| G-O1b | Mixed goals (zero, partial, exact, over) | 200 |
| G-O1c | After adding a goal | 200 |
| G-O1d | After adding money that completes a goal | 200 |
| G-O1e | After raising a completed goal's target | 200 |
| G-O1f | After deleting a completed goal | 200 |
| G-O1g | Isolation: another user's overview unaffected | 200 |
| G-O1h | Sum of targets above int max | 200 |

</details>

### `GET /goal`

| ID | Verdict | Severity | Case | HTTP | Evidence |
|---|---|---|---|--:|---|
| G-L2n | FAIL | medium | page_number = 10^19 (offset overflows 64 bits) | 500 | status 500; response leaks SQL/driver text=True; correlation id echoed=True; CORS header=None; module afterwards: overview 200, list 200 |
| G-L2o | FAIL | medium | Error body of that failure hides internals | 500 | error_message contains the raw driver error and SQL statement |
| G-L2p | FAIL | medium | page_size = 10^20 | 500 | status 500; response leaks SQL/driver text=True; correlation id echoed=True; CORS header=None; module afterwards: overview 200, list 200 |
| G-L2q | FAIL | medium | page_size = 2^64-1 (limit becomes 2^64) | 500 | status 500; response leaks SQL/driver text=True; correlation id echoed=True; CORS header=None; module afterwards: overview 200, list 200 |
| G-L2k | WARN | low | page_size = 1,000,000 | 200 | accepted, no upper bound on page_size; returned 3 of 3 |

<details><summary>36 passing cases</summary>

| ID | Case | HTTP |
|---|---|--:|
| G-X1b | X-User-ID missing | 422 |
| G-X2b | X-User-ID not a UUID | 422 |
| G-X2i | X-User-ID SQL-injection text | 422 |
| G-X3b | Valid UUID, no such user | 200 |
| G-X4e | User B list does not include A's goals | 200 |
| G-X6c | Sent correlation ID echoed on 200 response | 200 |
| G-X6e | Sent correlation ID echoed on 422 response | 422 |
| G-L1a | User with no goals | 200 |
| G-L1b | Default page: size 10, sorted by name (case-insensitive) | 200 |
| G-L1c | Page 2 with default size (last page) | 200 |
| G-L1d | page_size=11 with 12 goals | 200 |
| G-L1e | page_size=12 with 12 goals | 200 |
| G-L1f | page_size=13 with 12 goals | 200 |
| G-L1g | Exactly full last page (size 4, page 3) | 200 |
| G-L1h | Exactly full last page (size 6, page 2) | 200 |
| G-L1i | Page past the end | 200 |
| G-L1j | Walk all pages at size 5 | 200 |
| G-L1k | List items carry goal_id and goal_name only, IDs match the DB | 200 |
| G-L1l | Isolation: each user sees only own goals | 200 |
| G-L1m | Unknown query params (including user_id of another user) ignored | 200 |
| G-L1n | Documented 'top goals' call page_size=5 | 200 |
| G-L2a | Bad paging {'page_number': 0} | 422 |
| G-L2b | Bad paging {'page_number': -1} | 422 |
| G-L2c | Bad paging {'page_size': 0} | 422 |
| G-L2d | Bad paging {'page_size': -5} | 422 |
| G-L2e | Bad paging {'page_number': 'abc'} | 422 |
| G-L2f | Bad paging {'page_size': 'abc'} | 422 |
| G-L2g | Bad paging {'page_number': '1.5'} | 422 |
| G-L2h | Bad paging {'page_size': '2.5'} | 422 |
| G-L2i | Bad paging {'page_number': ''} | 422 |
| G-L2j | Bad paging {'page_size': ''} | 422 |
| G-U4c | Paging goals that share a name is stable | 200 |
| G-D1f | Deleted goal gone from list and overview; others intact | 200 |
| G-L1o | Sort order follows the current name after a rename | 200 |
| G-L2l | page_number = 1,000,000 | 200 |
| G-L2m | page_number = 10^18 (offset still fits 64 bits) | 200 |

</details>

### `GET /goal/{id}`

| ID | Verdict | Severity | Case | HTTP | Evidence |
|---|---|---|---|--:|---|
| G-G1f | WARN | low | Over-target remaining amount | 200 | remaining=-100.0; UI guide does not say it can be negative |
| G-G1h | WARN | low | Percentage precision | 200 | pct=33.33333333333333 (unrounded float) |

<details><summary>19 passing cases</summary>

| ID | Case | HTTP |
|---|---|--:|
| G-X1d | X-User-ID missing | 422 |
| G-X2d | X-User-ID not a UUID | 422 |
| G-X2j | X-User-ID upper-case UUID of the owner | 200 |
| G-X2k | X-User-ID owner UUID without dashes | 200 |
| G-X3c | Valid UUID, no such user, reading A's goal | 404 |
| G-X4a | User B acting on user A's goal | 404 |
| G-X5a1 | Malformed goal_id | 422 |
| G-X5a2 | Unknown goal_id | 404 |
| G-X5e | SQL-injection text as goal_id | 422 |
| G-X5f | Upper-case goal_id | 200 |
| G-X6d | Sent correlation ID echoed on 404 response | 404 |
| G-G1a | Nothing saved | 200 |
| G-G1b | Partially saved 300/1500 | 200 |
| G-G1c | One short 1499/1500 | 200 |
| G-G1d | Exactly reached 1500/1500 | 200 |
| G-G1e | Over target 1600/1500 | 200 |
| G-G1g | Repeating-decimal percentage 1/3 | 200 |
| G-G1i | Response carries exactly the documented fields | 200 |
| G-D1b | Read a deleted goal | 404 |

</details>

### `POST /goal`

| ID | Verdict | Severity | Case | HTTP | Evidence |
|---|---|---|---|--:|---|
| G-C1c | FAIL | high | Create without goal_description (documented optional) | 400 | rows added=0; error text exposes internal model name AddGoalDetailDBRequest=True |
| G-C1d | FAIL | high | Create with goal_description = null | 400 | rows added=0; error text exposes internal model name AddGoalDetailDBRequest=True |
| G-C3-256 | FAIL | high | Create a goal with a 256-character name | 500 | status 500; rows for user after: 1; error: {"error_message":"(pymysql.err.DataError) (1406, \"Data too long for column 'goal_name' at row 1\")\n[SQL: INSERT INTO goals (user_id, goal_id, goal_name, go… |
| G-U4a | FAIL | high | After renaming Alpha->Beta, create the freed name 'Alpha' | 200 | reply={'status': 'Goal already exists'}; goals now=['Beta'] |
| G-U4b | FAIL | high | After rename, create the new name 'Beta' again | 200 | reply={'status': 'success'}; goals now=['Beta', 'Beta'] |
| G-C3a | FAIL | medium | Empty name "" | 200 | stored names=[''] |
| G-C3b | FAIL | medium | Blank name '   ' | 200 | stored names=['   '] |
| G-C3c | FAIL | medium | Name of only tab/newline | 200 | stored names=['\t\n'] |
| G-C4a | FAIL | medium | Target 0 | 200 | DB: name='amt' desc='d' target=0 current=0 reached=0; GET reached=False pct=0.0 remaining=0.0; overview completed=1 total_goal_amount=0.0 |
| G-C4b | FAIL | medium | Target -100 | 200 | DB: name='amt' desc='d' target=-100 current=0 reached=0; GET reached=False pct=0.0 remaining=-100.0; overview completed=1 total_goal_amount=-100.0 |
| G-C4c | FAIL | medium | Decimal target 100.75 | 200 | sent 100.75, stored 101 |
| G-C4d | FAIL | medium | Decimal target 100.5 | 200 | sent 100.5, stored 100 |
| G-C4e | FAIL | medium | Decimal target 101.5 | 200 | sent 101.5, stored 102 |
| G-C4f | FAIL | medium | Decimal target 0.4 | 200 | sent 0.4, stored 0 |
| G-C1b | WARN | low | Create response lets caller learn the new goal ID | 200 | Body is only {status}; caller must list goals and match by name (create budget returns budget_id) |
| G-C2a | WARN | low | Same name again, different target and description | 200 | 200 with status string (documented in UI_API_GUIDE); original unchanged=True, rows=1 |
| G-C2d | WARN | low | Trailing tab variant 'Laptop\t' | 200 | rows 1->2; creates a visually identical goal |
| G-C2e | WARN | low | Trailing newline variant 'Laptop\n' | 200 | rows 2->3; creates a visually identical goal |
| G-C2f | WARN | low | Non-breaking space variant 'Lap\u00a0top' | 200 | rows 3->4; creates a visually identical goal |
| G-C3j | WARN | low | Leading/trailing spaces in name | 200 | stored '  Padded  ' |
| G-C3k | WARN | low | NUL character in name | 200 | stored ['nul\x00byte'] |
| G-C4n | WARN | low | Boolean target true | 200 | DB: name='booltarget' desc='d' target=1 current=0 reached=0 |

<details><summary>36 passing cases</summary>

| ID | Case | HTTP |
|---|---|--:|
| G-X1c | X-User-ID missing | 422 |
| G-X2c | X-User-ID not a UUID | 422 |
| G-X6f | Sent correlation ID echoed on 400 response | 400 |
| G-C1a | Create with description | 200 |
| G-C1e | Create with goal_description = "" | 200 |
| G-C2b | Case variant LAPTOP | 200 |
| G-C2c | Space variant ' Lap top ' | 200 |
| G-C2g | Same name, other user | 200 |
| G-C3d | 255-character name | 200 |
| G-C3e | 255-character description | 200 |
| G-C3f | 255 four-byte emoji name | 200 |
| G-C3g | Unicode name and description | 200 |
| G-C3h | SQL-like text | 200 |
| G-C3i | HTML/script and format characters | 200 |
| G-C3l | goal_name missing | 422 |
| G-C3m | goal_name null | 422 |
| G-C3n | goal_name is a number | 422 |
| G-C3o | goal_name is a list | 422 |
| G-C3p | goal_description is a number | 422 |
| G-C4g | Non-numeric target 'abc' | 422 |
| G-C4h | Target missing | 422 |
| G-C4i | Target null | 422 |
| G-C4j | Target empty string | 422 |
| G-C4k | Target is an object | 422 |
| G-C4l | Target '1,500' with thousands separator | 422 |
| G-C4m | Numeric string target '500' | 200 |
| G-C4o | Target = int max 2147483647 | 200 |
| G-C5a | Non-JSON body | 422 |
| G-C5b | No body | 422 |
| G-C5c | JSON array body | 422 |
| G-C5d | Empty object | 422 |
| G-C5e | Truncated JSON | 422 |
| G-C5f | Valid JSON sent as text/plain | 422 |
| G-C5g | Extra fields (saved amount, reached flag, goal_id, user_id) | 200 |
| G-U4g | Deleting the renamed goal frees its original name | 200 |
| G-D1g | Recreate the same name after delete | 200 |

</details>

### `PUT /goal/{id}`

| ID | Verdict | Severity | Case | HTTP | Evidence |
|---|---|---|---|--:|---|
| G-U2a | FAIL | high | Set saved amount to 0 | 200 | 200 success but goal_current_amount still 200 |
| G-U2e | FAIL | high | Reset saved to 0 together with another change | 200 | partial apply: name='upd-22' desc='changed too' target=1000 current=200 reached=0 |
| G-U2b | FAIL | medium | Set description to "" | 200 | 200 success but goal_description still 'original desc' |
| G-U2c | FAIL | medium | Set target to 0 | 200 | 200 success but goal_target_amount still 1000 |
| G-U2f | FAIL | medium | Rename to blank '    ' | 200 | stored name='    ' |
| G-U3b | FAIL | medium | Negative target | 200 | stored: name='upd-25' desc='original desc' target=-100 current=200 reached=1; GET=-300.0 remaining |
| G-U3c | FAIL | medium | Decimal saved amount 250.75 | 200 | sent 250.75, stored 251 |
| G-U3d | FAIL | medium | Decimal target 1000.5 | 200 | sent 1001.5, stored 1002 |
| G-U3e | FAIL | medium | Decimal saved amount 0.5 | 200 | sent 0.5, stored 0 |
| G-U3f | FAIL | medium | saved=99.6 on target 100 (rounds up to target) | 200 | stored target=100 current=100; GET reached=False pct=100.0 remaining=0.0 |
| G-U3g | FAIL | medium | target=100.4 on saved 100 (rounds down to saved) | 200 | stored target=100 current=100; GET reached=False pct=100.0 remaining=0.0 |
| G-U3h | FAIL | medium | target=0.4 (rounds to 0, bypassing the ignore-zero rule) | 200 | stored: name='upd-31' desc='original desc' target=0 current=0 reached=0; overview-completed rule (current>=target) now true but flag=0 |
| G-U4d | FAIL | medium | Rename onto an existing name | 200 | 2 goals named Gamma |
| G-U4e | FAIL | medium | Rename to a case/space variant of an existing name | 200 | stored name=' ep SILON' |
| G-U2d | FAIL | low | Set name to "" | 200 | 200 success but goal_name still 'upd-21' |
| G-U1m | WARN | low | Only unknown/misspelled fields | 200 | 200 success while row unchanged=True |

<details><summary>32 passing cases</summary>

| ID | Case | HTTP |
|---|---|--:|
| G-X1e | X-User-ID missing | 422 |
| G-X2e | X-User-ID not a UUID | 422 |
| G-X4b | User B acting on user A's goal | 404 |
| G-X5b1 | Malformed goal_id | 422 |
| G-X5b2 | Unknown goal_id | 404 |
| G-U1a | Only name | 200 |
| G-U1b | Only description | 200 |
| G-U1c | Only target (raise) | 200 |
| G-U1d | Only saved amount | 200 |
| G-U1e | All four fields | 200 |
| G-U1f | Empty body {} | 200 |
| G-U1g | All fields explicitly null | 200 |
| G-U1h | Lower target to below saved (flag -> true) | 200 |
| G-U1i | Target equal to saved (flag -> true) | 200 |
| G-U1j | Saved amount above target (flag -> true) | 200 |
| G-U1k | Lower saved amount after completion (flag -> false) | 200 |
| G-U1l | Update with identical values (no-op) | 200 |
| G-U1n | Body tries to override goal_id, user_id and reached flag | 200 |
| G-U1o | No body | 422 |
| G-U1p | Non-JSON body | 422 |
| G-U1q | Array body | 422 |
| G-U3a | Negative saved amount | 422 |
| G-U3i | Non-numeric target | 422 |
| G-U3j | Non-numeric saved amount | 422 |
| G-U3k | Name is a number | 422 |
| G-U3l | Target is a list | 422 |
| G-U3m | Numeric string saved amount '300' | 200 |
| G-U3n | 255-character name | 200 |
| G-U3o | 255-character description | 200 |
| G-U3p | Unicode and SQL-like name | 200 |
| G-U4f | Case-only rename of own goal | 200 |
| G-D1d | Edit a deleted goal | 404 |

</details>

### `PATCH /goal/{id}`

| ID | Verdict | Severity | Case | HTTP | Evidence |
|---|---|---|---|--:|---|
| G-A1j | FAIL | low | Add 0 to a target-0 goal does not change its state | 200 | reached before=False, after adding nothing=True (create never sets the flag, add does) |
| G-A2o | WARN | low | Numeric string '5' | 200 | coerced and applied: saved 1610->1615 |
| G-A2p | WARN | low | Boolean true | 200 | coerced and applied: saved 1615->1616 |
| G-A2q | WARN | low | Boolean false | 200 | coerced and applied: saved 1616->1616 |

<details><summary>32 passing cases</summary>

| ID | Case | HTTP |
|---|---|--:|
| G-X1f | X-User-ID missing | 422 |
| G-X2f | X-User-ID not a UUID | 422 |
| G-X4c | User B acting on user A's goal | 404 |
| G-X5c1 | Malformed goal_id | 422 |
| G-X5c2 | Unknown goal_id | 404 |
| G-X6g | Sent correlation ID echoed on 422 response | 422 |
| G-A1a | First add 300 | 200 |
| G-A1b | Repeated add 300 accumulates | 200 |
| G-A1c | Add 0 | 200 |
| G-A1d | Add 399 (one short) | 200 |
| G-A1e | Add 1 reaches target exactly | 200 |
| G-A1f | Add 500 past target | 200 |
| G-A1g | Add 0 on a completed goal | 200 |
| G-A1i | Add after target was raised above saved | 200 |
| G-A2a | Negative amount | 422 |
| G-A2b | Decimal 10.5 | 422 |
| G-A2c | Decimal string '10.5' | 422 |
| G-A2d | Negative string '-5' | 422 |
| G-A2e | Non-numeric 'abc' | 422 |
| G-A2f | Empty string | 422 |
| G-A2g | null | 422 |
| G-A2h | Field missing ({}) | 422 |
| G-A2i | Wrong field name 'amount' | 422 |
| G-A2j | No body | 422 |
| G-A2k | Non-JSON body | 422 |
| G-A2l | Bare number body | 422 |
| G-A2m | Object as amount | 422 |
| G-A2n | Whole float 10.0 | 200 |
| G-A2r | Extra fields alongside amount | 200 |
| G-D1e | Add money to a deleted goal | 404 |
| G-A1k | Add that lands exactly on int max | 200 |
| G-A1h | Adding to one goal leaves others unchanged | 200 |

</details>

### `DELETE /goal/{id}`

<details><summary>8 passing cases</summary>

| ID | Case | HTTP |
|---|---|--:|
| G-X1g | X-User-ID missing | 422 |
| G-X2g | X-User-ID not a UUID | 422 |
| G-X4d | User B acting on user A's goal | 404 |
| G-X5d1 | Malformed goal_id | 422 |
| G-X5d2 | Unknown goal_id | 404 |
| G-D1a | Delete own (completed) goal | 200 |
| G-D1c | Delete again | 404 |
| G-D1h | Delete with an unexpected body | 200 |

</details>

### `GET /transaction`

| ID | Verdict | Severity | Case | HTTP | Evidence |
|---|---|---|---|--:|---|
| T-C3m | FAIL | critical | Caller filters by the other user's budget_id after the rejected create | 200 | returns caller's orphan rows labelled with the victim's budget_name |
| T-C4m | FAIL | high | Listed 'expense'-looking rows vs budget spent after type variants | 200 | expense-looking rows=[('EXPENSE', 10.0), ('expense ', 10.0), ('Expense', 10.0), (' expense', 10.0)], budget spent=0 |
| T-L1i | FAIL | medium | Newest-first order once unvalidated dates exist | 200 | string sort gives order=['xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx', 'abc', '26-12-2026', '2030-07-01', '2026-9-1', '2026-13-45', '2026-12-28T10:30:00Z', '2026-12-20', '2026-02-30', '2025-01… |
| T-L2g | FAIL | medium | from_date='abc' | 200 | status=200, returned dates=[]. Filters are compared as plain strings (database/transaction.py:30-35) |
| T-L2h | FAIL | medium | to_date='abc' | 200 | status=200, returned dates=['2027-01-01', '2026-12-31', '2026-12-15', '2026-12-01', '2026-06-15', '2026-01-01', '2025-12-31']. Filters are compared as plain strings (database/transaction.py:30-35) |
| T-L2i | FAIL | medium | from_date='2026-13-45' | 200 | status=200, returned dates=['2027-01-01']. Filters are compared as plain strings (database/transaction.py:30-35) |
| T-L2j | FAIL | medium | from_date='31-12-2026' | 200 | status=200, returned dates=[]. Filters are compared as plain strings (database/transaction.py:30-35) |
| T-L2k | FAIL | medium | to_date='2026-12' (month only) | 200 | status=200, returned dates=['2026-06-15', '2026-01-01', '2025-12-31']. Filters are compared as plain strings (database/transaction.py:30-35) |
| T-L2l | FAIL | medium | from_date='2026-1-1' (not padded) | 200 | status=200, returned dates=['2027-01-01', '2026-12-31', '2026-12-15', '2026-12-01']. Filters are compared as plain strings (database/transaction.py:30-35) |
| T-L2m | FAIL | medium | SQL-like from_date | 200 | status=200, returned dates=['2027-01-01', '2026-12-31', '2026-12-15', '2026-12-01', '2026-06-15', '2026-01-01', '2025-12-31']. Filters are compared as plain strings (database/transaction.py:30-35) |
| T-L2n | FAIL | medium | 2000-character from_date | 200 | status=200, returned dates=[]. Filters are compared as plain strings (database/transaction.py:30-35) |
| T-L4d | FAIL | medium | Huge paging value page_size=1e20 | 500 | status=500, leaks=True |
| T-L4f | FAIL | medium | Huge paging value page_number=1e19 | 500 | status=500, leaks=True |
| T-L4g | FAIL | medium | Huge paging value page_number=1e40 | 500 | status=500, leaks=True |
| T-L1h | WARN | low | Same-date order is consistent between page sizes and has a defined tie-break | - | page sizes whose order differs from the one-shot list=[]; ties are ordered by the storage engine (no tie-breaker in ORDER BY, database/transaction.py:75-76), so it is not guaranteed and not creation o… |
| T-L4b | WARN | low | page_size=100000 (no upper limit) | 200 | status=200; accepted uncapped (Query has ge=1 only, endpoints/transaction.py:28) |
| X6-long | WARN | low | 8000-character X-Correlation-ID | 200 | status=200, echoed_len=8000; client value is logged and echoed without a length or format limit |

<details><summary>61 passing cases</summary>

| ID | Case | HTTP |
|---|---|--:|
| T-C1d | Expense and budgeted income appear in list with budget_name | 200 |
| T-C3o | Victim's view after the other user's rows | 200 |
| T-L1a | Rows inserted out of date order are returned newest first | 200 |
| T-L1b | List item fields and budget_name per row | 200 |
| T-L1c | Default page size and has_more with 12 rows | 200 |
| T-L1d11 | has_more with page_size=11, 12 rows | 200 |
| T-L1d12 | has_more with page_size=12, 12 rows | 200 |
| T-L1d13 | has_more with page_size=13, 12 rows | 200 |
| T-L1e2_10 | page 2 size 10 (last partial page) | 200 |
| T-L1e2_6 | page 2 size 6 (last full page) | 200 |
| T-L1e1_6 | page 1 size 6 (first of two) | 200 |
| T-L1e3_6 | page 3 size 6 (past the end) | 200 |
| T-L1e100_10 | page 100 size 10 (far past the end) | 200 |
| T-L1f | Paging by 2 over distinct dates | - |
| T-L1g | Paging over 60 rows with the same date (page sizes 1,2,3,5,7,10,25,59) | - |
| T-L2a | from_date only (inclusive) | 200 |
| T-L2b | to_date only (inclusive) | 200 |
| T-L2c | from_date and to_date (inclusive both ends) | 200 |
| T-L2d | from_date = to_date | 200 |
| T-L2e | Range with no rows | 200 |
| T-L2f | from_date after to_date | 200 |
| T-L2o | Empty from_date and to_date | 200 |
| T-L2p | Date filter combined with paging | 200 |
| T-L3a | budget_id filter on own budget | 200 |
| T-L3b | budget_id filter with another user's budget | 200 |
| T-L3c | budget_id filter with unknown UUID | 200 |
| T-L3d | budget_id filter malformed | 422 |
| T-L3e | budget_id filter empty string | 422 |
| T-L3f | budget_id filter SQL-like | 422 |
| T-L3g | budget_id filter upper case | 200 |
| T-L3h | budget_id filter without hyphens | 200 |
| T-L3i | budget_id filter urn:uuid: form | 200 |
| T-L3j | budget_id + from_date + to_date + paging combined | 200 |
| T-L4a1 | page_number=0 | 422 |
| T-L4a2 | page_number=-1 | 422 |
| T-L4a3 | page_number=abc | 422 |
| T-L4a4 | page_number=1.5 | 422 |
| T-L4a5 | page_number empty | 422 |
| T-L4a6 | page_size=0 | 422 |
| T-L4a7 | page_size=-5 | 422 |
| T-L4a8 | page_size=abc | 422 |
| T-L4a9 | page_size=2.5 | 422 |
| T-L4a10 | page_size empty | 422 |
| T-L4c | Huge paging value page_size=1e18 | 200 |
| T-L4e | Huge paging value page_number=1e18 | 200 |
| T-L4h | List still works after huge paging values | 200 |
| T-L4i | User with no transactions | 200 |
| T-L4j | Isolation between two users' lists | 200 |
| T-L4k | Unknown query params incl. user_id of another user | 200 |
| T-L4l | Stray limit/offset params | 200 |
| T-L1j | Paging over 300 rows on 3 dates across 2 budgets (page sizes 1,4,7,10,25,50,99,150,299) | - |
| T-D1g | Transaction still listed, unchanged, after PUT/DELETE calls | 200 |
| X1-get | X-User-ID missing | 422 |
| X2-get | X-User-ID not a UUID (7 variants) | 422 |
| X2-upper | X-User-ID upper case | 200 |
| X2-nohyphen | X-User-ID without hyphens | 200 |
| X3-get | X-User-ID valid but no such user | 200 |
| X3-get2 | Unknown user filtering by a real budget_id | 200 |
| X6-200get | X-Correlation-ID on 200 response | 200 |
| X6-422 | X-Correlation-ID on 422 response | 422 |
| X6-500 | X-Correlation-ID on 500 response | 500 |

</details>

### `POST /transaction`

| ID | Verdict | Severity | Case | HTTP | Evidence |
|---|---|---|---|--:|---|
| T-C3l | FAIL | critical | Expense on ANOTHER user's budget_id | 404 | response 404 yet rows stored=1 referencing victim budget; caller's GET /transaction shows victim budget name=True; victim budget changed=False. Insert commits before ownership check (use_cases/transac… |
| T-C3n | FAIL | critical | Income on ANOTHER user's budget_id | 200 | status=200, rows stored=1; list now returns [('attacker-expense', 'Victim-Secret-Medical'), ('attacker-income', 'Victim-Secret-Medical')]. No ownership check for income at all |
| T-C2a | FAIL | high | Expense with budget_id omitted | 400 | rows stored despite error=1 (budget_id=[None]), visible_in_list=False, body leaks pydantic model name=True. Insert commits before budget update (domain/use_cases/transaction.py:121-139); UpdateAmountI… |
| T-C2b | FAIL | high | Expense with budget_id null | 400 | rows stored despite error=1 (budget_id=[None]), visible_in_list=False, body leaks pydantic model name=True. Insert commits before budget update (domain/use_cases/transaction.py:121-139); UpdateAmountI… |
| T-C2c | FAIL | high | Client retries the failed no-budget expense | 400 | two failed requests (400,400) left 2 hidden rows; no API can list or delete them |
| T-C3a | FAIL | high | budget_id unknown UUID, expense | 500 | status=500, rows stored=0, leaks internals=True, own spent changed=False |
| T-C3b | FAIL | high | budget_id unknown UUID, income | 500 | status=500, rows stored=0, leaks internals=True, own spent changed=False |
| T-C3c | FAIL | high | budget_id malformed 'abc', expense | 500 | status=500, rows stored=0, leaks internals=True, own spent changed=False |
| T-C3d | FAIL | high | budget_id empty string, expense | 500 | status=500, rows stored=0, leaks internals=True, own spent changed=False |
| T-C3e | FAIL | high | budget_id empty string, income | 500 | status=500, rows stored=0, leaks internals=True, own spent changed=False |
| T-C3f | FAIL | high | budget_id 37 characters, expense | 500 | status=500, rows stored=0, leaks internals=True, own spent changed=False |
| T-C3g | FAIL | high | budget_id own id with trailing space | 404 | status=404, rows stored=1, leaks internals=False, own spent changed=False |
| T-C3g2 | FAIL | high | Own budget_id with trailing space: clean reproduction on a new budget | 404 | status=404; rows stored=1 with stored budget_id length=36 (MySQL truncates the trailing space); listed under the budget=[('trailing-space-repro', 30.0)]; budget spent=0 (expected 30). Spent no longer… |
| T-C3h | FAIL | high | budget_id SQL-like text | 500 | status=500, rows stored=0, leaks internals=True, own spent changed=False |
| T-C3j | FAIL | high | Expense against a deleted budget | 500 | status=500, rows=0, leaks=True |
| T-C4b | FAIL | high | transaction_type 'Expense' | 200 | stored type=['Expense']; budget spent 0->0. No enum check; only exact 'expense' updates the budget (use_cases/transaction.py:125) |
| T-C4c | FAIL | high | transaction_type 'EXPENSE' | 200 | stored type=['EXPENSE']; budget spent 0->0. No enum check; only exact 'expense' updates the budget (use_cases/transaction.py:125) |
| T-C4e | FAIL | high | transaction_type 'expense ' trailing space | 200 | stored type=['expense ']; budget spent 0->0. No enum check; only exact 'expense' updates the budget (use_cases/transaction.py:125) |
| T-C4f | FAIL | high | transaction_type ' expense' leading space | 200 | stored type=[' expense']; budget spent 0->0. No enum check; only exact 'expense' updates the budget (use_cases/transaction.py:125) |
| T-C5b | FAIL | high | Negative expense -50 after 100 spent | 200 | status=200; stored=[-50]; spent 100->50; sum(expense rows)=50; reached=0 over=0 limit=1000; leaks=False. No amount lower bound (CreateTransactionRequest.transaction_amount is a bare float) |
| T-C5c | FAIL | high | Negative expense on an unused budget | 200 | status=200; stored=[-500]; spent 0->-500; sum(expense rows)=-500; reached=0 over=0 limit=100; leaks=False. Spent goes negative |
| T-C5e | FAIL | high | Decimal amount 10.5 | 200 | status=200; stored=[10]; spent 0->10; sum(expense rows)=10; reached=0 over=0 limit=1000; leaks=False. Column is INT; 200 returned and value silently changed |
| T-C5f | FAIL | high | Decimal amount 99.99 | 200 | status=200; stored=[100]; spent 0->100; sum(expense rows)=100; reached=0 over=0 limit=1000; leaks=False.  |
| T-C5g | FAIL | high | Decimal amount 0.4 | 200 | status=200; stored=[0]; spent 0->0; sum(expense rows)=0; reached=0 over=0 limit=1000; leaks=False. Accepted, becomes 0 |
| T-C5j | FAIL | high | Expense 1 then 0.5: spent vs sum of expense rows | 200 | status=200; stored=[0]; spent 1->2; sum(expense rows)=1; reached=0 over=0 limit=1000; leaks=False. Row and budget total are rounded independently |
| T-C5q | FAIL | high | Amount INT max + 1 | 500 | status=500; stored=[]; spent 0->0; sum(expense rows)=0; reached=0 over=0 limit=1000; leaks=True.  |
| T-C5r | FAIL | high | Amount INT min - 1 | 500 | status=500; stored=[]; spent 0->0; sum(expense rows)=0; reached=0 over=0 limit=1000; leaks=True.  |
| T-C5s | FAIL | high | Amount 1e20 | 500 | status=500; stored=[]; spent 0->0; sum(expense rows)=0; reached=0 over=0 limit=1000; leaks=True.  |
| T-C5t | FAIL | high | Amount 1e308 | 500 | status=500; stored=[]; spent 0->0; sum(expense rows)=0; reached=0 over=0 limit=1000; leaks=True.  |
| T-C5u | FAIL | high | Amount NaN literal | 500 | status=500; stored=[]; spent 0->0; sum(expense rows)=0; reached=0 over=0 limit=1000; leaks=True.  |
| T-C5v | FAIL | high | Amount Infinity literal | 500 | status=500; stored=[]; spent 0->0; sum(expense rows)=0; reached=0 over=0 limit=1000; leaks=True.  |
| T-C5w | FAIL | high | Amount -Infinity literal | 500 | status=500; stored=[]; spent 0->0; sum(expense rows)=0; reached=0 over=0 limit=1000; leaks=True.  |
| T-C5x | FAIL | high | Amount 1e400 (parses to inf) | 500 | status=500; stored=[]; spent 0->0; sum(expense rows)=0; reached=0 over=0 limit=1000; leaks=True.  |
| T-C5y | FAIL | high | Amount string 'NaN' | 500 | status=500; stored=[]; spent 0->0; sum(expense rows)=0; reached=0 over=0 limit=1000; leaks=True.  |
| T-C6a | FAIL | high | transaction_date 'abc' | 200 | stored=['abc']; spent 1->2; leaks=False. Date is a free string, no format validation |
| T-C6b | FAIL | high | transaction_date '2026-13-45' | 200 | stored=['2026-13-45']; spent 2->3; leaks=False.  |
| T-C6c | FAIL | high | transaction_date '26-12-2026' (DD-MM-YYYY) | 200 | stored=['26-12-2026']; spent 3->4; leaks=False.  |
| T-C7d | FAIL | high | transaction_info 256 characters | 500 | rows=0; stored_len=None; round_trip_exact=None; leaks=True.  |
| T-C1e | FAIL | medium | Income without budget (budget_id omitted) then list | 200 | stored=True, visible_in_list=False. List inner-joins budget (domain/database/transaction.py:71-72). UI_API_GUIDE lists this as a known limitation. |
| T-C1f | FAIL | medium | Income without budget (budget_id null) then list | 200 | stored=True, visible_in_list=False. List inner-joins budget (domain/database/transaction.py:71-72). UI_API_GUIDE lists this as a known limitation. |
| T-C4a | FAIL | medium | transaction_type 'foo' | 200 | stored type=['foo']; budget spent 0->0. No enum check; only exact 'expense' updates the budget (use_cases/transaction.py:125) |
| T-C4d | FAIL | medium | transaction_type empty string | 200 | stored type=['']; budget spent 0->0. No enum check; only exact 'expense' updates the budget (use_cases/transaction.py:125) |
| T-C4g | FAIL | medium | transaction_type 'Income' | 200 | stored type=['Income']; budget spent 0->0. No enum check; only exact 'expense' updates the budget (use_cases/transaction.py:125) |
| T-C4h | FAIL | medium | transaction_type SQL-like text | 200 | stored type=["transfer'; DROP TABLE x;--"]; budget spent 0->0. No enum check; only exact 'expense' updates the budget (use_cases/transaction.py:125) |
| T-C4i | FAIL | medium | transaction_type 37 characters | 500 | rows=0, leaks=True |
| T-C5d | FAIL | medium | Negative income | 200 | status=200; stored=[-200]; spent 0->0; sum(expense rows)=0; reached=0 over=0 limit=1000; leaks=False.  |
| T-C5h | FAIL | medium | 89.6 on limit 100: stored spent vs flag | 200 | status=200; stored=[90]; spent 0->90; sum(expense rows)=90; reached=0 over=0 limit=100; leaks=False. Flags computed from the unrounded float before MySQL rounds (database/budget.py:447-458) |
| T-C5i | FAIL | medium | 100.4 on limit 100: stored spent vs over flag | 200 | status=200; stored=[100]; spent 0->100; sum(expense rows)=100; reached=1 over=1 limit=100; leaks=False. Same cause as T-C5h |
| T-C6d | FAIL | medium | transaction_date empty string | 200 | stored=['']; spent 4->5; leaks=False.  |
| T-C6e | FAIL | medium | transaction_date '2026-02-30' (impossible day) | 200 | stored=['2026-02-30']; spent 5->6; leaks=False.  |
| T-C6f | FAIL | medium | transaction_date '2026-9-1' (not zero padded) | 200 | stored=['2026-9-1']; spent 6->7; leaks=False. Sorts and filters wrongly as a string |
| T-C6g | FAIL | medium | transaction_date ISO datetime | 200 | stored=['2026-12-28T10:30:00Z']; spent 7->8; leaks=False.  |
| T-C6h | FAIL | medium | transaction_date 50 junk characters | 200 | stored=['xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx']; spent 8->9; leaks=False.  |
| T-C6i | FAIL | medium | transaction_date 51 characters | 500 | stored=[]; spent 9->9; leaks=True.  |
| T-C6l | FAIL | medium | transaction_date SQL-like text | 200 | stored=["' OR 1=1 --"]; spent 11->12; leaks=False.  |
| T-C7j | FAIL | medium | 100,000 characters | 500 | rows=0; stored_len=None; round_trip_exact=None; leaks=True. No max_length on the request model; error echoes the whole payload |
| X3-post-exp | FAIL | medium | Unknown user: expense on a real budget | 500 | status=500, rows=0, budget unchanged=True, leaks=True (user FK violation surfaces as 500) |
| X3-post-exp0 | FAIL | medium | Unknown user: expense without budget | 500 | status=500, rows=0, budget unchanged=True, leaks=True (user FK violation surfaces as 500) |
| X3-post-inc | FAIL | medium | Unknown user: income without budget | 500 | status=500, rows=0, budget unchanged=True, leaks=True (user FK violation surfaces as 500) |
| X3-post-incb | FAIL | medium | Unknown user: income on a real budget | 500 | status=500, rows=0, budget unchanged=True, leaks=True (user FK violation surfaces as 500) |
| T-C5a | FAIL | low | Expense amount 0 | 200 | status=200; stored=[0]; spent 0->0; sum(expense rows)=0; reached=0 over=0 limit=1000; leaks=False.  |
| T-C5p | FAIL | low | Boolean true as amount | 200 | status=200; stored=[1]; spent 0->1; sum(expense rows)=1; reached=0 over=0 limit=1000; leaks=False. Coerced to 1 |
| T-C7a | FAIL | low | transaction_info empty | 200 | rows=1; stored_len=0; round_trip_exact=True; leaks=False.  |
| T-C7b | FAIL | low | transaction_info only whitespace | 200 | rows=1; stored_len=5; round_trip_exact=True; leaks=False.  |
| T-C7i | FAIL | low | control characters and NUL | 200 | rows=1; stored_len=20; round_trip_exact=True; leaks=False. Stored as-is |
| T-C7v | FAIL | low | NaN literal in a string field (validation error must still serialise) | 400 | status=400 |
| T-C6j | WARN | medium | transaction_date outside the budget month (budget is 2026-12) | 200 | stored=['2025-01-15']; spent 9->10; leaks=False. Accepted and counted against the December 2026 budget |
| T-C8 | WARN | medium | Identical request sent twice | 200 | statuses 200,200; rows=2; distinct ids=2; spent=80. ID includes current time, so a double-submit double counts, and it cannot be undone because DELETE is not implemented |
| T-C1i | WARN | low | Expense on a limit-0 budget: flags | 200 | db={'spent': 5, 'alloc': 0, 'reached': 0, 'over_': 1}; api={"budget_id":"c47fdbb6-2fae-50ee-bc46-661b9fbe0f72","budget_name":"ZeroLimit","budget_allocated_amount":0.0,"budget_spent_amount":5.0,"budget… |
| T-C3p | WARN | low | Another user's budget_id can be computed rather than leaked | - | budget_id = uuid5(constant namespace, user_id + name + month) (shared/Utility/generate_id.py:44-61); checked offline, no extra request |
| T-C6k | WARN | low | transaction_date far in the future | 200 | stored=['2030-07-01']; spent 10->11; leaks=False. Accepted and counted against the December 2026 budget |

<details><summary>48 passing cases</summary>

| ID | Case | HTTP |
|---|---|--:|
| T-C1a | Expense on own budget | 200 |
| T-C1c | Income with budget_id | 200 |
| T-C1g89 | Expense-path flags at 89% of limit 100 | 200 |
| T-C1g90 | Expense-path flags at 90% of limit 100 | 200 |
| T-C1g100 | Expense-path flags at 100% of limit 100 | 200 |
| T-C1g101 | Expense-path flags at 101% of limit 100 | 200 |
| T-C1h | Two expenses accumulate and cross 90% | 200 |
| T-C3i | budget_id as a number | 422 |
| T-C3k | Own budget_id in upper case | 200 |
| T-C4j | transaction_type None | 422 |
| T-C4k | transaction_type 1 | 422 |
| T-C4l | transaction_type ['expense'] | 422 |
| T-C5k | Non-numeric 'abc' | 422 |
| T-C5l | Empty string amount | 422 |
| T-C5m | null amount | 422 |
| T-C5n | Array amount | 422 |
| T-C5o | Numeric string '45' | 200 |
| T-C5z1 | Income of INT max 2147483647 | 200 |
| T-C5z2 | Expense of INT max on an unused budget (spent stays within INT) | 200 |
| T-C6m | transaction_date 20261228 | 422 |
| T-C6n | transaction_date None | 422 |
| T-C7c | transaction_info 255 characters | 200 |
| T-C7e | 255 emoji (4-byte characters) | 200 |
| T-C7f | multi-script unicode | 200 |
| T-C7g | SQL-like text and format markers | 200 |
| T-C7h | HTML/script text | 200 |
| T-C7k | Lone UTF-16 surrogate in transaction_info | 400 |
| T-C7l1 | Missing transaction_type | 422 |
| T-C7l2 | Missing transaction_info | 422 |
| T-C7l3 | Missing transaction_amount | 422 |
| T-C7l4 | Missing transaction_date | 422 |
| T-C7m | Empty JSON object | 422 |
| T-C7n | Non-JSON body | 422 |
| T-C7o | Truncated JSON | 422 |
| T-C7p | Empty body | 422 |
| T-C7q | JSON array body | 422 |
| T-C7r | JSON string body | 422 |
| T-C7s | text/plain content type with JSON body | 422 |
| T-C7t | Form-encoded body | 422 |
| T-C7u | Numbers/objects in string fields | 422 |
| T-C7w | Extra fields user_id / transaction_id in body | 200 |
| X1-post | X-User-ID missing | 422 |
| X2-post | X-User-ID not a UUID (7 variants) | 422 |
| X6-200post | X-Correlation-ID on 200 response | 200 |
| X6-400 | X-Correlation-ID on 400 response | 400 |
| X6-404 | X-Correlation-ID on 404 response | 404 |
| X6-500post | X-Correlation-ID on 500 response | 500 |
| T-HEALTH | End-of-run health: write and read on transaction and budget modules | 200 |

</details>

### `PUT /transaction/{id}`

| ID | Verdict | Severity | Case | HTTP | Evidence |
|---|---|---|---|--:|---|
| T-U1a | NOT_IMPLEMENTED | high | update: existing own transaction | 200 | reports success (status 200, body 'null') and does nothing; db_unchanged=True. endpoints/transaction.py:112-153 |
| T-U1b | NOT_IMPLEMENTED | medium | update: unknown ID | 200 | reports success (status 200, body 'null') and does nothing; db_unchanged=True. endpoints/transaction.py:112-153 |
| T-U1c | NOT_IMPLEMENTED | medium | update: another user's transaction | 200 | reports success (status 200, body 'null') and does nothing; db_unchanged=True. endpoints/transaction.py:112-153 |
| X4-put | NOT_IMPLEMENTED | medium | Another user acting on my transaction | 200 | no ownership check (placeholder); db_unchanged=True |
| X3-put | NOT_IMPLEMENTED | low | Unknown user | 200 | null |
| X5-put4 | NOT_IMPLEMENTED | low | Path ID unknown UUID | 200 | null |

<details><summary>10 passing cases</summary>

| ID | Case | HTTP |
|---|---|--:|
| T-U1d | update: malformed ID | 422 |
| T-U1e | update: X-User-ID missing | 422 |
| T-U1f | update: empty ID (trailing slash on collection) | 307 |
| X1-put | X-User-ID missing | 422 |
| X2-put | X-User-ID not a UUID (7 variants) | 422 |
| X5-put1 | Path ID malformed | 422 |
| X5-put2 | Path ID numeric | 422 |
| X5-put3 | Path ID SQL-like | 422 |
| X5-put5 | Path ID encoded traversal | 404 |
| X6-put | X-Correlation-ID on 200 response | 200 |

</details>

### `DELETE /transaction/{id}`

| ID | Verdict | Severity | Case | HTTP | Evidence |
|---|---|---|---|--:|---|
| T-D1a | NOT_IMPLEMENTED | high | delete: existing own transaction | 200 | reports success (status 200, body 'null') and does nothing; db_unchanged=True. endpoints/transaction.py:112-153 |
| T-D1b | NOT_IMPLEMENTED | medium | delete: unknown ID | 200 | reports success (status 200, body 'null') and does nothing; db_unchanged=True. endpoints/transaction.py:112-153 |
| T-D1c | NOT_IMPLEMENTED | medium | delete: another user's transaction | 200 | reports success (status 200, body 'null') and does nothing; db_unchanged=True. endpoints/transaction.py:112-153 |
| X4-del | NOT_IMPLEMENTED | medium | Another user acting on my transaction | 200 | no ownership check (placeholder); db_unchanged=True |
| X3-del | NOT_IMPLEMENTED | low | Unknown user | 200 | null |
| X5-del4 | NOT_IMPLEMENTED | low | Path ID unknown UUID | 200 | null |

<details><summary>9 passing cases</summary>

| ID | Case | HTTP |
|---|---|--:|
| T-D1d | delete: malformed ID | 422 |
| T-D1e | delete: X-User-ID missing | 422 |
| T-D1f | delete: empty ID (trailing slash on collection) | 307 |
| X1-del | X-User-ID missing | 422 |
| X2-del | X-User-ID not a UUID (7 variants) | 422 |
| X5-del1 | Path ID malformed | 422 |
| X5-del2 | Path ID numeric | 422 |
| X5-del3 | Path ID SQL-like | 422 |
| X5-del5 | Path ID encoded traversal | 404 |

</details>

### Cross-cutting (routing, CORS, stale reads, outages)

| ID | Verdict | Severity | Case | HTTP | Evidence |
|---|---|---|---|--:|---|
| C4 | FAIL | critical | 30 parallel expense creates on one budget | - | codes={500: 21, 200: 9}; 200s=9/30; rows stored=12 (sum 201); budget_spent=154; expected spent=465; failed-but-row-stored=3; elapsed=0.45s \| errors: 6x 500 {"error_message":"Method 'rollback()' can't… |
| C4-ghost | FAIL | critical | Rows from failed (500) concurrent creates surface later | - | 3 extra rows of 500'd requests were left pending in the shared session and committed by a later request. Only 9 of 30 got 200, but 15 c4 rows exist. Budget spent=454 vs rows sum 531 (permanent drift o… |
| C5a | FAIL | critical | Parallel mixed reads and writes (80 requests, 40 workers) | - | codes={500: 57, 200: 23}; txn rows=18/20, expense rows sum=52, budget spent=6, 500-but-stored=10. Errors: 9x GET budget/{id} 500 {"error_message":"This Session's transaction has been rolled back due t… |
| C5a-after | FAIL | critical | State of budget module after C5a (5 s later, sequential single requests) | - | Permanent outage until restart. GET /budget/overview: 500 \| GET /budget: 500 \| GET /budget/{id}: 500 \| POST /budget: 500 \| PATCH /budget/{id}: 500 \| DELETE /budget/{id}: 500 \| POST expense (rows… |
| C6-budget-lost | FAIL | critical | Expense posted after spent was changed outside the server | 200 | DB spent 500 -> 110: the server added 10 to its stale value and overwrote the newer one (read-modify-write in Python on a stale snapshot, database/budget.py:436-461) |
| C6-goal-lost | FAIL | critical | Add money after current amount was changed outside the server | 200 | DB current 700 -> 10 (stale read-modify-write; external update lost) |
| G-C3-after | FAIL | critical | State of goal module after the 256-character create (one call per endpoint) | - | Permanent outage until restart: 7/7 goal endpoints 500. GET /goal/overview: 500 \| GET /goal: 500 \| GET /goal/{id}: 500 \| POST /goal: 500 \| PUT /goal/{id}: 500 \| PATCH /goal/{id}: 500 \| DELETE /g… |
| C3-500 | FAIL | high | 500 body shape and content | 500 | error_message = str(exc): SQL text, table/constraint names and bound parameters are returned (api_server.py:51-58) |
| C6-budget | FAIL | high | Budget changed directly in the DB, then read | 200 | DB spent=500 limit=2000; API spent=100.0 limit=1000.0. Budget reads never end the shared session's transaction |
| C6-budget-ov | FAIL | high | Overview after the direct DB change | 200 | API spent=110.0 total=101000.0; DB spent=510 total=102000 |
| C6-goal | FAIL | high | Goal changed directly in the DB, then read | 200 | DB current=700 name=C6Goal-5ee930-renamed; API current=0.0 name='C6Goal-5ee930'. Same stale-snapshot cause in the goal module |
| C6-goal-ov | FAIL | high | Goal overview after the direct DB change | 200 | api={"total_goals_count":1,"total_goals_completed":0,"total_amount_saved":0.0,"total_goal_amount":1000.0} |
| C6-txn | FAIL | high | Transaction row changed directly in the DB, then listed | 200 | DB has info='changed-in-db', amount=999; API returned info='before-change', amount=10.0. Read path never commits/rolls back the shared session, so REPEATABLE READ keeps serving the old snapshot (datab… |
| C6-txn-del | FAIL | high | Row deleted directly in the DB, then listed | 200 | deleted row still returned |
| C6-txn-ins | FAIL | high | Row inserted directly in the DB, then listed | 200 | returned 1 row(s), DB has 2 |
| C6-txn-name | FAIL | high | Budget renamed directly in the DB, then listed | 200 | budget_name returned='C6TxnBudget' |
| C7 | FAIL | high | Drop the server's DB connections, then keep calling | - | killed 5 DB connections; reads never self-recover; only recovered after another path called rollback(). GET before drop: 200 \| GET#1 after drop: 500 \| GET#2 after drop: 500 \| GET#3 after drop: 500… |
| C1-500 | FAIL | medium | CORS header on 500 response | 500 | allow-origin=None. 500s are produced by the Exception handler outside CORSMiddleware (api_server.py:51-59), so a browser app cannot read the error |
| C1-500post | FAIL | medium | CORS header on 500 response | 500 | allow-origin=None. 500s are produced by the Exception handler outside CORSMiddleware (api_server.py:51-59), so a browser app cannot read the error |
| C3-400 | FAIL | medium | 400 body shape | 400 | shape matches the guide but the text is a raw pydantic error naming internal model UpdateAmountInBudgetDBRequest; row also stored (T-C2) |
| C1c | WARN | low | X-Correlation-ID readable by browser JS | 200 | expose-headers=''; CORSMiddleware has no expose_headers (api_server.py:28-34) |
| C1d | WARN | low | Arbitrary origin with credentials | 200 | allow-origin=http://evil.example, allow-credentials=true; allow_origins=['*'] with allow_credentials=True reflects any origin (dev setting) |

<details><summary>40 passing cases</summary>

| ID | Case | HTTP |
|---|---|--:|
| G-R1a | Wrong method / trailing slash on goal route | 405 |
| G-R1b | Wrong method / trailing slash on goal route | 405 |
| G-R1c | Wrong method / trailing slash on goal route | 405 |
| G-R1d | Wrong method / trailing slash on goal route | 422 |
| G-R1e | Wrong method / trailing slash on goal route | 405 |
| G-R1f | Wrong method / trailing slash on goal route | 307 |
| G-R1g | Wrong method / trailing slash on goal route | 307 |
| G-Z1 | Module healthy after the whole run (create, list, get, edit, add, overview, delete) | 200 |
| X6-405 | X-Correlation-ID on 405 response | 405 |
| X6-404route | X-Correlation-ID on 404 response | 404 |
| C1a | CORS preflight | - |
| C1b | CORS preflight for DELETE | - |
| C1-200get | CORS header on 200 response | 200 |
| C1-200post | CORS header on 200 response | 200 |
| C1-422 | CORS header on 422 response | 422 |
| C1-400 | CORS header on 400 response | 400 |
| C1-404 | CORS header on 404 response | 404 |
| C1-405 | CORS header on 405 response | 405 |
| C1-404route | CORS header on 404 response | 404 |
| C2a1 | Wrong method | 405 |
| C2a2 | Wrong method | 405 |
| C2a3 | Wrong method | 405 |
| C2a4 | Wrong method | 405 |
| C2a5 | Wrong method | 405 |
| C2a6 | Wrong method | 405 |
| C2a7 | Wrong method | 405 |
| C2b1 | Unknown route | 404 |
| C2b2 | Unknown route | 404 |
| C2b3 | Unknown route | 404 |
| C2b4 | Unknown route | 404 |
| C2b5 | Unknown route | 404 |
| C2c | Trailing slash | 307 |
| C2d | Trailing slash on create follows redirect | - |
| C2e | OPTIONS without CORS preflight headers | 405 |
| C3-404 | 404 body shape | 404 |
| C3-422 | 422 body shape | 422 |
| C6-txn-heal | Same read after one successful API write on the module | 200 |
| C6-budget-heal | Read after a successful write on the module | 200 |
| C0 | Baseline health of all three modules before destructive cases | - |
| C5b | 30 parallel adds of 10 on one goal | - |

</details>

