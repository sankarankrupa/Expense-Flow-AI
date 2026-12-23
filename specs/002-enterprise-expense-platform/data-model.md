# Target Data Model — PostgreSQL

**Status:** Proposed logical model. Generate physical DDL/Alembic only after review.

| Entity | Key fields and relationships |
|---|---|
| users | id, employee_code, name, email (unique), password_hash, department_id, manager_id, is_active, created_at, updated_at |
| roles | id, code (unique: EMPLOYEE/MANAGER/FINANCE/ADMIN), name |
| user_roles | user_id, role_id; unique pair |
| departments | id, code (unique), name |
| expense_categories | id, code (unique), name, active, per_claim_limit_minor, monthly_limit_minor, currency |
| expense_claims | id, reference (unique), employee_id, category_id, department_id, title, expense_date, amount_minor, currency, business_purpose, description, project_code, payment_method, status, created_at, updated_at, submitted_at |
| expense_items | id, claim_id, item_date, merchant, description, amount_minor, metadata |
| receipts | id, claim_id, uploaded_by, storage_key, original_filename, media_type, size_bytes, checksum, created_at |
| approval_history | id, claim_id, actor_id, action, from_status, to_status, comment, created_at |
| payments | id, claim_id (unique where one final payment), paid_amount_minor, currency, payment_reference, paid_at, recorded_by |
| notifications | id, user_id, claim_id nullable, event_type, title, body, read_at, created_at, dedupe_key unique |
| audit_logs | id, actor_id nullable, action, entity_type, entity_id, metadata_json, created_at |
| policy_rules | id, category_id nullable, rule_code, configuration_json, active, effective_from, effective_to |

## Constraints and indexes
- All foreign keys use deliberate delete behavior; financial/audit history must not cascade-delete.
- `amount_minor > 0`; amounts are integer minor units for INR and other supported currencies only where currency exponent is defined.
- Unique email and employee_code; unique claim reference; unique user-role pair; unique notification dedupe key.
- Index claims on `(employee_id, status, expense_date)`, `(category_id, expense_date, status)`, `(department_id, expense_date)`, and approval queue `(status, submitted_at)`.
- Add checks for allowed lifecycle status and non-negative payment amounts.
- Use UTC timestamps; preserve expense date as a date (not timezone-shifted timestamp).
- Store secrets/password hashes only in users; never store raw passwords.
