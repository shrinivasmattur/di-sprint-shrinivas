# Annapoorna Tiffin Centre

Lunch ordering and kitchen operations for corporate offices served by Annapoorna Tiffin Centre in Mysuru.

**Live demo:** Pending deployment. See [DEPLOYMENT.md](./DEPLOYMENT.md) for Render and Vercel setup.

## What it does

- Office coordinators submit daily vegetarian and non-vegetarian lunch quantities.
- Same-day orders submitted at or after **10:00 AM IST** are rejected by the backend and remain visible for auditing.
- Orders are associated with the office's assigned kitchen so kitchen staff can view preparation totals.
- Owners review orders and analytics, manage offices, and reassign offices between kitchens.
- Role-based accounts separate owner, office, and kitchen access.

## Technology

- **Frontend:** React, TypeScript, Vite, Tailwind CSS
- **Backend:** Django, Django REST Framework, JWT authentication
- **Database:** PostgreSQL
- **Deployment:** Vercel (frontend), Render (backend)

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

Edit `backend/.env` with your local PostgreSQL connection details and a strong `SECRET_KEY`, then run:

```powershell
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

To load sample kitchens, offices, users, and orders, use a throwaway local password:

```powershell
python manage.py seed_annapoorna --password "<local-demo-password>" --with-history
```

### Frontend

In another terminal:

```powershell
cd frontend
npm ci
Copy-Item .env.example .env
npm run dev
```

The local Vite app runs at `http://localhost:5173`; the API defaults to `http://127.0.0.1:8000`. Set `VITE_API_BASE_URL` to the backend origin when using a different local API address.

## Tests and CI

Run backend tests from `backend`:

```powershell
python manage.py test --verbosity=2
```

The [GitHub Actions workflow](./.github/workflows/ci-cd.yml) runs backend tests against PostgreSQL and builds the frontend. Its deployment job runs on pushes to `main` when the required deployment secrets are configured.

## Office accounts

Creating an office does not create its login account. Add the office first, then create a user in Django Admin with role **Office Coordinator** and assign that office. Use the user's configured username and password to sign in.

For production database, CORS, Vercel, and Render configuration, follow [DEPLOYMENT.md](./DEPLOYMENT.md).
