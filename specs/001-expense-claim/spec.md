# Feature Spec: Expense Claim

Spec version: v4 (v4 adds the visual design and summary tiles, see `ui-spec.md`. Backend behaviour is unchanged from v2.)

## Summary

Employees submit expense claims against a category. Each category has a spending limit. The employee's manager approves or rejects the claim.

## Actors

- **Employee**: submits claims and views their own claims.
- **Manager**: an employee who manages others. Approves or rejects claims from direct reports.

## Seed data

Created on first start when the database is empty. Currency is INR.

| id | name | role | manager_id |
|----|------|------|-----------|
| 1 | Carol Manager | MANAGER | null |
| 2 | Alice Employee | EMPLOYEE | 1 |
| 3 | Bob Employee | EMPLOYEE | 1 |

| code | name | per-claim limit | monthly limit |
|------|------|-----------------|---------------|
| TRAVEL | Travel | 20000.00 | 50000.00 |
| MEALS | Meals | 2000.00 | 10000.00 |
| ACCOMMODATION | Accommodation | 15000.00 | 40000.00 |
| SUPPLIES | Office Supplies | 5000.00 | 10000.00 |

The monthly limit is stored from v1 but only enforced from v2.

## Functional scope

- FR-6 (v2) Spending summary: for an employee and a month, show per category how much is used against the monthly limit.
- FR-7 (v2) The claimant withdraws their own SUBMITTED claim. The claim is kept with status WITHDRAWN.

## Functional scope (v1)

- FR-1 Submit a claim with category, amount, expense date and description.
- FR-2 List claims, filterable by employee, by manager (direct reports), by status and by category.
- FR-3 Manager approves a submitted claim.
- FR-4 Manager rejects a submitted claim and must give a comment.
- FR-5 List employees and categories (needed by the UI).

## Business rules added in v2

- BR-9 Monthly limit: the sum of the employee's SUBMITTED and APPROVED claims in the same category whose expense date falls in the same calendar month as the new claim, plus the new amount, must not exceed the category monthly limit. Violation is 422 `MONTHLY_LIMIT_EXCEEDED`. A total exactly equal to the limit is allowed.
- BR-10 Receipt window: expense date must not be more than 30 days before today. A date exactly 30 days before today is allowed. Violation is 422 `EXPENSE_TOO_OLD`.
- BR-11 Duplicate detection: a claim is a duplicate when the same employee already has a SUBMITTED or APPROVED claim with the same category, expense date and amount. Violation is 409 `DUPLICATE_CLAIM`.
- BR-12 Only the claimant may withdraw, and only while SUBMITTED.
- BR-13 REJECTED and WITHDRAWN claims never count towards the monthly limit and never count as duplicates.
- BR-14 Validation order on submit: category exists, future date, too old, per-claim limit, duplicate, monthly limit.

## Business rules (v1)

- BR-1 Amount must be greater than zero, at most 2 decimal places, and at most 9,999,999.99.
- BR-2 Expense date must not be after today. Today comes from the injectable clock.
- BR-3 Description is required, 1 to 200 characters after trimming.
- BR-4 Amount must not exceed the category per-claim limit.
- BR-5 A new claim starts with status SUBMITTED.
- BR-6 Only the manager of the claimant may approve or reject.
- BR-7 Only SUBMITTED claims may be approved or rejected.
- BR-8 Rejection requires a non-blank comment. Approval comment is optional.

## Acceptance criteria (v1)

- AC-1 Given a valid claim, when submitted, then the response is 201 and status is SUBMITTED.
- AC-2 Given a MEALS claim of 2000.01, when submitted, then the response is 422 with code `OVER_CLAIM_LIMIT`.
- AC-3 Given a MEALS claim of exactly 2000.00, when submitted, then it is accepted.
- AC-4 Given an amount of 0, a negative amount, or more than 2 decimal places, when submitted, then the response is 422 with code `VALIDATION_ERROR`.
- AC-5 Given an expense date after today, when submitted, then the response is 422 with code `FUTURE_DATE`.
- AC-6 Given an empty or whitespace description, when submitted, then the response is 422 with code `VALIDATION_ERROR`.
- AC-7 Given a submitted claim, when its manager approves, then status is APPROVED and `decidedAt` is set.
- AC-8 Given a submitted claim, when its manager rejects with a comment, then status is REJECTED and the comment is stored.
- AC-9 Given a reject call with a missing or blank comment, then the response is 422 with code `COMMENT_REQUIRED` and the claim stays SUBMITTED.
- AC-10 Given a claim that is not SUBMITTED, when approve or reject is called, then the response is 409 with code `INVALID_STATE`.
- AC-11 Given an employee who is not the manager of the claimant, when they approve or reject, then the response is 403 with code `FORBIDDEN`.
- AC-12 Given an unknown claim id or category id, then the response is 404 with code `NOT_FOUND`.
- AC-13 Given a missing or unknown `X-Employee-Id` header on a write call, then the response is 401 with code `UNAUTHENTICATED`.

## Acceptance criteria added in v2

- AC-14 Given an employee with 5000.00 and 5000.00 SUBMITTED in SUPPLIES in December 2026, when they submit any further SUPPLIES claim dated in December 2026, then the response is 422 with code `MONTHLY_LIMIT_EXCEEDED`.
- AC-15 Given 5000.00 SUBMITTED in SUPPLIES in a month, when the employee submits 5000.00 more on a different date in that month, then it is accepted (total equals the limit).
- AC-16 Given a REJECTED or WITHDRAWN claim, when the employee submits claims that would exceed the limit only if it were counted, then they are accepted.
- AC-17 Given claims in another month or by another employee, when the employee submits, then those claims are not counted.
- AC-18 Given an expense date 31 days before today, then the response is 422 with code `EXPENSE_TOO_OLD`. Given exactly 30 days before today, then it is accepted.
- AC-19 Given an existing SUBMITTED or APPROVED claim with the same category, date and amount, when the same employee submits it again, then the response is 409 with code `DUPLICATE_CLAIM`.
- AC-20 Given the same fields but a different amount, a different date, or an original that is REJECTED or WITHDRAWN, then the new claim is accepted.
- AC-21 Given an employee, when `GET /api/employees/{id}/spending` is called, then one row per category is returned with `used`, `monthlyLimit`, `remaining` and `perClaimLimit`, for the current month by default or for `?month=YYYY-MM`.
- AC-22 Given an unknown employee, the spending call returns 404. Given a malformed month, it returns 422 `VALIDATION_ERROR`.
- AC-23 Given a SUBMITTED claim, when its claimant calls DELETE, then the response is 204 and the status becomes WITHDRAWN.
- AC-24 Given a claim that is not SUBMITTED, when its claimant calls DELETE, then the response is 409 with code `INVALID_STATE`.
- AC-25 Given someone who is not the claimant, when they call DELETE, then the response is 403 with code `FORBIDDEN`.
- AC-26 Given a WITHDRAWN claim, when a manager approves or rejects it, then the response is 409 with code `INVALID_STATE`.

## Out of scope

SSO, receipts upload, multi-currency, payment processing, multi-level approval, notifications.
