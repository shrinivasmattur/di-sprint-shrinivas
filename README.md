# Annapoorna Tiffin Centre

Annapoorna Tiffin Centre is a lunch-ordering and kitchen-operations portal for offices served by kitchens in Mysuru.

**Live application:** [Open the frontend](https://di-sprint-shrinivas-vercel.vercel.app/)

**Backend health check:** [Check API status](https://di-sprint-shrinivas.onrender.com/api/health/)
For deployment and environment configuration, see [DEPLOYMENT.md](./DEPLOYMENT.md).

## Client problem

When offices send lunch quantities through separate calls, messages, or spreadsheets, staff may need to consolidate counts manually and work out which kitchen should prepare each order. This can make it harder to keep offices, kitchens, and owners aligned, and to review late submissions.

## What was built

The application provides one role-based workflow for:

- **Office coordinators** to submit vegetarian and non-vegetarian meal quantities for a delivery date and review their office's order history.
- **Kitchen staff** to view accepted orders for their kitchen, including consolidated meal counts, an office-by-office breakdown, and estimated order value based on that kitchen's configured per-box prices.
- **Owners** to review orders and late submissions, view kitchen totals and analytics, create offices, and assign offices to kitchens.
- **The backend** to route orders to the office's assigned kitchen and enforce the same-day ordering cutoff at **10:00 AM Asia/Kolkata time**. Late same-day orders are rejected but retained for review.

## Before-and-after example (illustrative)

The repository's demo data contains **4 sample offices** and **2 kitchens**. To show how the workflow changes, assume each office submits one order on a sample day:

**Before — manual-workflow example**

- 4 offices × 1 submission each = **4 separate requests** to collect and reconcile.
- Someone must manually group the requests by the **2 responsible kitchens**.

**After — using the application**

- The same 4 offices × 1 order each = **4 structured order records**; the number of orders is not reduced.
- Orders are associated with their assigned kitchen and appear in **2 kitchen dashboards** for preparation.
- The owner can review the same orders in one place, including late submissions.

This is a workflow-count illustration based on demo data, **not a measured client result**. The project has no verified before-and-after data for time saved, order errors, or operating costs. Those should be measured during real use before claiming an efficiency improvement.

## Try the deployed application

1. Open the [frontend](https://di-sprint-shrinivas-vercel.vercel.app/).
2. Sign in with an account for the role you want to demonstrate: owner, kitchen staff, or office coordinator.
3. Use the role-specific dashboard:
   - Office: submit an order and inspect order history.
   - Kitchen: review accepted quantities and office-wise orders.
   - Owner: review totals, analytics, late orders, and office assignments.

Configure kitchen veg and non-veg prices in Django Admin under **Kitchens**. The kitchen dashboard uses the current configured prices to estimate the value of accepted orders; this is not a payment-received total. Demo account passwords are configured through the deployment environment; do not put passwords or other secrets in this README. The quick-fill buttons on the login screen fill usernames only.

## Technology

- **Frontend:** React, TypeScript, Vite, Tailwind CSS, Recharts
- **Backend:** Django, Django REST Framework, JWT authentication
- **Database:** PostgreSQL in production
- **Deployment:** Vercel for the frontend; Render for the backend and managed PostgreSQL
- **Time handling:** Asia/Kolkata (IST) for the order cutoff and displayed operational timestamps

## Run locally

### Backend

From the repository root in PowerShell:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Configure `backend/.env` with a local PostgreSQL connection and a strong local `SECRET_KEY`. Then apply migrations and start Django:

```powershell
python manage.py migrate
python manage.py runserver
```

To create a local Django Admin user:

```powershell
python manage.py createsuperuser
```

To load sample kitchens, offices, users, and orders into the configured local database, set a throwaway demo password:

```powershell
python manage.py seed_annapoorna --password "<local-demo-password>" --with-history
```

The seed command creates or updates demo records and sets the demo accounts' passwords. Do not run it against a production database containing real operational data.

### Frontend

In another terminal:

```powershell
cd frontend
npm ci
Copy-Item .env.example .env
npm run dev
```

The local Vite application runs at `http://localhost:5173`; the backend defaults to `http://127.0.0.1:8000`. Set `VITE_API_BASE_URL` in the frontend environment file if the backend uses another origin. For a production build, it must be the public HTTPS backend origin without an `/api` path.

## Data and accounts

Production business records are stored in the Render PostgreSQL database. The main application data includes users and roles, kitchens, offices and assignments, orders, and meal quantities. The database connection is configured through environment variables; never commit database URLs, passwords, or secret keys.

Creating an office does not create its login account. Create the office first, then create a user with the **Office Coordinator** role and assign that office. Each office user should receive a separate account.

## Tests and CI

Run backend tests from the `backend` directory:

```powershell
python manage.py test --verbosity=2
```

The [GitHub Actions workflow](./.github/workflows/ci-cd.yml) checks Django and migrations, runs backend tests against PostgreSQL, and builds the frontend.

## AI tools used

- Antigravity AI
- ChatGPT
- GitHub copilot
