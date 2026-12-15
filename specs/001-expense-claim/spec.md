# Feature Spec: Expense Claim

Spec version: v1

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

## Functional scope (v1)

- FR-1 Submit a claim with category, amount, expense date and description.
- FR-2 List claims, filterable by employee, by manager (direct reports), by status and by category.
- FR-3 Manager approves a submitted claim.
- FR-4 Manager rejects a submitted claim and must give a comment.
- FR-5 List employees and categories (needed by the UI).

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

## Out of scope

SSO, receipts upload, multi-currency, payment processing, multi-level approval, notifications.
