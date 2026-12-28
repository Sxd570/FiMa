# FiMa `api/api` test plan

Date: 2026-12-28. Testing only; no application code is changed.

## Scope

17 endpoints under `/api/v1`: 6 budget, 7 goal, 4 transaction.
`/login` and `/signup` are **out of scope**. Test users are inserted straight into the database.

## Where requests go

All requests go to your running server on port 8001. No other server instance is started, and the server is not restarted by the tester.

**What this means for ordering:** each database module shares one SQLAlchemy session and several write paths never roll back, so one failed write can leave a module returning 500 until restart. Cases that can do that are marked **[crash]** and run last. Once a module is broken, other crash cases in it can only be run after you restart the server.

## Verdicts

| Verdict | Meaning |
|---|---|
| PASS | Status, body and database state are what a correct API would give |
| FAIL | Crash, 500, wrong data, data corruption, security hole, or documented behaviour not met |
| WARN | Works, but the behaviour is questionable and needs a decision |
| NOT_IMPLEMENTED | Placeholder endpoint |

Severity for FAIL/WARN: **critical** (outage, data corruption or cross-user access), **high** (common input gives a wrong result or 500), **medium** (edge input mishandled), **low** (cosmetic or contract nit).

## Rules for every case

- Bad input should get a 4xx with a clear message, leave the database unchanged and not leak SQL or internals.
- Another user's resource should get a 404 and stay unchanged.
- After any 500, probe the same module with a normal read to see whether the server is still healthy.
- Check the database after writes; a 200 alone is not a pass.

## Checks applied to every endpoint

| ID | Case | Expected |
|---|---|---|
| X1 | `X-User-ID` missing | 422 |
| X2 | `X-User-ID` not a UUID | 422 |
| X3 | `X-User-ID` valid but no such user | Reads: empty or 404. Writes (**[crash]**): 4xx, never 500 |
| X4 | Another user acting on your resource (by-ID routes) | 404, no change |
| X5 | Path ID malformed / unknown | 422 / 404 |
| X6 | `X-Correlation-ID` | Generated when absent, echoed when sent, present on errors |

## Budget

| ID | Endpoint | Cases | Expected |
|---|---|---|---|
| B-C1 | `POST /budget` | With and without `description` | 200, `budget_id`, row stored |
| B-C2 | | **[crash]** Same name and month twice, then a normal request | 409; server stays healthy |
| B-C3 | | Same name other month; case and space variants in same month | New month OK; case variants are duplicates, spacing variants are not |
| B-C4 | | Empty or blank name; 255 chars, 256 chars **[crash]**; unicode; SQL-like text | Blank rejected; >255 gives 4xx; text stored literally |
| B-C5 | | Month `2026-13`, `2026-00`, `abc`, `2026-1`, empty, `2026-12-01` **[crash]** | 4xx |
| B-C6 | | Limit 0, negative, decimal, numeric string, non-numeric, null, int max, int max + 1 **[crash]**, NaN **[crash]** | Negative, non-numeric and overflow give 4xx; decimals kept or rejected, not silently rounded |
| B-C7 | | Missing fields, non-JSON body, extra fields, description 256 chars **[crash]** | 422 / 422 / ignored / 4xx |
| B-L1 | `GET /budget` | Sorting, default page size, `has_more` at N-1, N, N+1, last and past-end page | Sorted by name; `has_more` exact |
| B-L2 | | `page_number`/`page_size` 0, negative, non-int, huge | 422 or bounded result, never 500 |
| B-L3 | | Month missing, invalid, empty month; other user's data | 422 / 4xx / empty / hidden |
| B-G1 | `GET /budget/{id}` | Spend at 0, 89, 90, 100, 101 % | Remaining, percentage and both flags correct |
| B-G2 | | Limit 0 with spend | Sensible percentage and flags |
| B-O1 | `GET /budget/overview` | Empty month; mixed budgets at 0/89/90/99/100/101 % | Totals equal the sum of budgets; near and over counts correct |
| B-O2 | | All limits 0; invalid or missing month | Consistent numbers / 4xx / 422 |
| B-U1 | `PATCH /budget/{id}` | Raise, lower, below spent, equal to spent | Flags recalculated, same rule as the expense path |
| B-U2 | | 0, negative, decimal, overflow **[crash]**, missing or wrong field | 4xx for invalid; server stays healthy |
| B-D1 | `DELETE /budget/{id}` | Delete, read, delete again | 200, 404, 404 |
| B-D2 | | **[crash]** Budget that has transactions, then a normal request | Success with defined handling, or 409; server stays healthy |
| B-D3 | | Recreate the same name and month after delete | Clean budget with no stale state |

## Goal

| ID | Endpoint | Cases | Expected |
|---|---|---|---|
| G-C1 | `POST /goal` | With and without `goal_description` (documented optional) | 200 both; caller can learn the new ID |
| G-C2 | | Same name; case and space variants; same name other user | Clear duplicate response; other user OK |
| G-C3 | | Empty or blank name; 255 chars, 256 chars **[crash]**; unicode; SQL-like text | Blank rejected; >255 gives 4xx |
| G-C4 | | Target 0, negative, decimal, non-numeric, overflow **[crash]**, missing | 4xx for invalid; server stays healthy |
| G-L1 | `GET /goal` | Sorting, paging, `has_more`, bad paging values, isolation | As for budgets |
| G-G1 | `GET /goal/{id}` | Zero, partial, exactly reached, over target | Remaining, percentage, reached flag correct |
| G-O1 | `GET /goal/overview` | Empty user; mixed goals; after add, edit, delete | Counts and sums match the goals |
| G-U1 | `PUT /goal/{id}` | Each field alone, all together, empty body | Only sent fields change |
| G-U2 | | Set current to 0; description to `""`; target to 0 | Applied, or rejected with 4xx; never silently ignored |
| G-U3 | | Negative, decimal, overflow **[crash]**, 256-char name **[crash]** | 4xx; server stays healthy |
| G-U4 | | Rename, then create the old name and the new name; rename onto an existing name | Uniqueness follows current names |
| G-A1 | `PATCH /goal/{id}` | Add, repeated add, add 0, reach and exceed target | Amount accumulates; flag correct |
| G-A2 | | Negative, decimal, `10.0`, `"5"`, missing, overflow **[crash]** | 4xx for invalid; server stays healthy |
| G-D1 | `DELETE /goal/{id}` | Delete, delete again, recreate same name | 200, 404, fresh goal at 0 |

## Transaction

| ID | Endpoint | Cases | Expected |
|---|---|---|---|
| T-C1 | `POST /transaction` | Expense; income with and without budget | Expense raises spent; income does not; all visible in list |
| T-C2 | | Expense with no `budget_id` | 4xx and **no row stored** |
| T-C3 | | `budget_id` unknown, malformed, empty, or another user's | 4xx/404, no row stored, no other user's data exposed |
| T-C4 | | Type `foo`, `Expense`, `EXPENSE`, empty | 4xx |
| T-C5 | | Amount 0, negative, decimal, non-numeric, overflow, cumulative overflow of spent **[crash]** | 4xx; spent always equals the sum of expenses |
| T-C6 | | Date `abc`, `2026-13-45`, `26-12-2026`, empty, >50 chars, outside budget month | 4xx (outside month: defined behaviour) |
| T-C7 | | Info empty, 255 vs 256 chars, unicode, SQL-like; missing fields | Sensible 4xx; no SQL leak |
| T-C8 | | Identical request twice | Defined behaviour |
| T-L1 | `GET /transaction` | Newest first; paging over many same-date rows | Stable order, no duplicates or gaps across pages |
| T-L2 | | `from_date`, `to_date`, both (inclusive), from after to, bad formats | Correct filtering / 4xx |
| T-L3 | | `budget_id` filter: own, other user's, unknown, malformed; combined filters | Correct / empty / empty / 422 |
| T-L4 | | Bad paging values; empty user; isolation | 422 / empty / hidden |
| T-U1 | `PUT /transaction/{id}` | Existing, unknown, other user's, malformed ID, missing header | Placeholder: should not report success (501 or 404) |
| T-D1 | `DELETE /transaction/{id}` | Same as T-U1 | Same; database unchanged |

## Cross-cutting

| ID | Case | Expected |
|---|---|---|
| C1 | CORS preflight and response headers on 200, 4xx and 500 | Headers present on all |
| C2 | Wrong method, unknown route, trailing slash | 405 / 404 / works or clean redirect |
| C3 | Error body shape across 400, 404, 422, 500 | Matches `docs/UI_API_GUIDE.md`; no internals |
| C4 | **[crash]** 30 parallel expense creates on one budget | All succeed; spent equals the sum |
| C5 | **[crash]** Parallel mixed reads and writes; parallel goal adds | No 500s, no lost updates, server healthy |
| C6 | Data changed directly in the database, then read | New value returned |
| C7 | **[crash]** The server's database connection is dropped, then requests | Recovers without restart |

## Execution

Sub-agents run the calls. Because they share one server, testers that touch the same database session never run at the same time.

1. **Safe pass, step 1:** Budget and Goal testers in parallel (they use different sessions).
2. **Safe pass, step 2:** Transaction tester alone (it also uses the budget session). Includes C1-C3 and C6.
3. **Crash pass:** one tester, one case at a time: C4, C5, then one budget and one goal crash case. Further crash cases need a restart by you. C7 is last.

Then the findings are checked against the raw results, test data is removed, and the report is written to `docs/api_test_report.md`.
