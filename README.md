# Expense Claim: Spec-Driven Development demo

# cd "C:\Users\krupasankaran.mr\OneDrive - Sonata Software Limited\2026\expense-claim\backend"
# .\.venv\Scripts\Activate.ps1
# uvicorn app.main:app --reload --port 8000

# cd "C:\Users\krupasankaran.mr\OneDrive - Sonata Software Limited\2026\expense-claim\frontend"
# npm run dev



**Start with `GUIDE.html`** (open it in a browser). On Windows, `run.bat` starts both servers.

Feature: employees submit expense claims against a category, a manager approves or rejects, and spending limits are enforced per category (per claim and per month).
Stack: React 18 + Vite, FastAPI, SQLAlchemy, SQLite. Spec layout follows GitHub Spec-Kit.

## Where things are

| Path | What it is |
|---|---|
| `.specify/memory/constitution.md` | Project rules (stack, layering, exact money, 85% coverage gate, no manual code edits) |
| `specs/001-expense-claim/spec.md` | Functional scope, business rules, acceptance criteria |
| `specs/001-expense-claim/ui-spec.md` | UI requirements |
| `specs/001-expense-claim/plan.md` | Stack, layout, libraries |
| `specs/001-expense-claim/data-model.md` | Tables and columns |
| `specs/001-expense-claim/contracts/rest-api.md` | REST contract and error codes |
| `specs/001-expense-claim/tasks.md` | Task breakdown per iteration |
| `SPEC_CHANGELOG.md` | Iteration log with test counts and coverage |
| `backend/`, `frontend/` | **Generated** code. Do not edit by hand. |

## Run it

Backend (Python 3.11+):
```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --port 8000
```
Frontend (Node 18+), in a second terminal:
```bash
cd frontend
npm install
npm run dev        # http://localhost:5173, proxies /api to :8000
```
Use the **Acting as** dropdown to switch between Carol (manager), Alice and Bob. Submit a claim as Alice, then switch to Carol to approve or reject it. Watch the spending bars change colour as a category nears its monthly limit.

## Run the tests
```bash
cd backend  && pytest                 # fails if line coverage is below 85%
cd frontend && npm test               # vitest with an 85% line threshold
```

## Changing behaviour (the SPEC-first workflow)
1. Edit the spec files only. Add or change a rule and its acceptance criteria.
2. Regenerate: in your agent, run `/speckit-plan`, `/speckit-tasks`, `/speckit-analyze`, `/speckit-implement` (older versions write them as `/speckit.plan` and so on).
3. Run both test suites.
4. Add a row to `SPEC_CHANGELOG.md` and commit the spec change and the regeneration as separate commits.

## How this repo was produced
The spec files are laid out the way Spec-Kit expects, and the code was generated from them by Claude in a single session, in four iterations (see the changelog and git tags). The Spec-Kit CLI itself was not run here. Before you present this, re-run the workflow once in your own Spec-Kit or Kiro setup (`specify init`, then the slash commands above, pointing at these spec files) so you can show the tool producing the code live.
