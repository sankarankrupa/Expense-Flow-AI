# UI Spec (added in v3)

Stack: React 18, Vite, plain JavaScript (JSX), Vitest, React Testing Library. Dev server proxies `/api` to `http://localhost:8000`.
Money is shown as Indian rupees with the `en-IN` locale, for example `₹1,250.50`.

## Screens

One page with these regions.

### Header
- Title "Expense Claims".
- Select labelled **Acting as** listing employees from `GET /api/employees`. The first employee is selected on load. Changing it reloads all data. Every write call sends `X-Employee-Id` for the selected employee.

### Spending (UI-1)
- Month picker labelled **Month** (`type="month"`), default is the current month as `YYYY-MM`.
- One card per category from `GET /api/employees/{id}/spending?month=...`. Each card shows the category name, the text `₹used of ₹monthlyLimit used`, the text `Per claim max ₹perClaimLimit` and a progress bar.
- The progress bar has `role="progressbar"`, an accessible name `<Category> usage`, and `aria-valuenow` equal to used divided by monthlyLimit as a whole percent, capped at 100.
- Bar state: class `ok` below 80 percent, `warn` from 80 to 99 percent, `full` at 100 percent.
- Changing the month reloads the cards.

### Submit a claim (UI-2)
- Fields: **Category** (select, option text is `Name (max ₹perClaimLimit)`), **Amount** (number, step 0.01), **Expense date**, **Description**.
- Submit button **Submit claim**.
- On success: clear amount and description, show "Claim submitted", reload spending and both tables.
- On any API error: show `error.message` in an element with role `alert` inside the form. The form keeps its values.
- Client check: if amount, date or description is empty, show "Please fill in all fields" and do not call the API.

### My claims (UI-3)
- Table of `GET /api/claims?employeeId={id}` with columns Date, Category, Amount, Description, Status, Manager comment, Action.
- Status is a badge with the status text.
- SUBMITTED rows have a **Withdraw** button that calls `DELETE /api/claims/{id}` and reloads. Other rows have no action.
- When empty, show "No claims yet".

### Team claims (UI-4, only when the acting employee has role MANAGER)
- Heading "Team claims".
- **Status** filter with options SUBMITTED (default), APPROVED, REJECTED, WITHDRAWN, All.
- Table of `GET /api/claims?managerId={id}&status=...` (status omitted for All) with columns Employee, Category, Date, Amount, Description, Status, Action.
- SUBMITTED rows have a comment input, an **Approve** button and a **Reject** button. Approve calls the approve endpoint with `{comment}` (omitted when empty).
- UI-5 Reject with an empty or blank comment does not call the API and shows "A comment is required to reject" in the page alert. Reject with a comment calls the reject endpoint.
- After any decision, reload spending and both tables. API errors appear in the page alert.
- When empty, show "No claims".

## Non-functional
- Components never call `fetch`. All calls go through `src/api.js`.
- `src/api.js` throws an `Error` with the server `error.message` and a `code` property for non-2xx responses, and handles 204 with no body.
- `src/format.js` holds `formatMoney` and `currentMonth`.

## Visual design and dashboard (added in v4)

Backend behaviour and the REST contract are unchanged. All text, labels, roles and class names required by UI-1 to UI-5 stay the same. No new runtime dependencies.

- UI-6 **Hero header.** A gradient header (indigo, violet, pink) holds the title, the line "Submit, track and approve expenses in one place" and the **Acting as** select.
- UI-7 **Summary tiles.** A region named "Summary" shows four coloured tiles for the selected employee and month:
  - "Spent": sum of `used` over all categories.
  - "Budget left": sum of `remaining` over all categories.
  - "Awaiting approval": number of the employee's claims with status SUBMITTED.
  - "Approved claims": number of the employee's claims with status APPROVED.
  The two counts cover all of the employee's claims, whatever the month.
- UI-8 **Category identity.** Each category has its own colour and a decorative icon (hidden from assistive technology) on its spending card: TRAVEL blue, MEALS orange, ACCOMMODATION violet, SUPPLIES teal. Each card also shows "₹remaining left". The progress bar keeps the ok, warn and full colours.
- UI-9 **Polish.** White rounded panels, coloured status badges with a dot, tinted table headers, an initials avatar beside each employee name in Team claims, visible keyboard focus, motion only when the user has not asked for reduced motion, and no sideways page scroll at 390px width (wide tables scroll inside their panel).
