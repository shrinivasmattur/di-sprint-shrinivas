<<<<<<< HEAD
# Annapoorna Tiffin Centre — Lunch Orders & Kitchen Counts

Full-stack operations platform for **Annapoorna Tiffin Centre (Mysuru)** managing daily corporate lunch box orders across two preparation kitchens with strict server-side **10:00 AM IST (`Asia/Kolkata`)** cutoff enforcement.

## Tech Stack
- **Frontend:** React.js, TypeScript, Tailwind CSS, Recharts, Lucide React (deployed on Vercel)
- **Backend:** Python, Django, Django REST Framework, SimpleJWT (deployed on Render)
- **Database:** MySQL 8.0 (`PyMySQL`)
- **CI/CD:** GitHub Actions (automated MySQL tests on every push, conditional deploy on `main`)

## Sample Kitchen Assignments (Configurable by Owner)
| Kitchen Code | Kitchen Name | Assigned Sample Offices |
| :--- | :--- | :--- |
| `K1` | Mysuru Central Kitchen | Saraswathipuram Bank Branch, Law College Office, Hospital Admin |
| `K2` | Hebbal Hub Kitchen | Hebbal Software Office |

## Sample Orders Seeded by `seed_annapoorna`
1. **Hospital Admin:** 30 Veg at `08:40 AM IST` → **Accepted** (`K1`)
2. **Hebbal Software Office:** 40 Veg, 20 Non-Veg at `09:12 AM IST` → **Accepted** (`K2`)
3. **Saraswathipuram Bank Branch:** 15 Veg at `09:58 AM IST` → **Accepted** (`K1`)
4. **Law College Office:** 10 Non-Veg at `10:04 AM IST` → **Rejected (Late)** (`K1`, excluded from kitchen prep counts)

## Business Rule: 10:00 AM IST Cutoff
- Enforced strictly on the Django backend using `timezone.now().astimezone(ZoneInfo("Asia/Kolkata"))`.
- Same-day orders (`delivery_date == today IST`) submitted at or after `10:00:00 AM IST` are persisted with `status='REJECTED'` for owner/office audit visibility and return HTTP `400 Bad Request`.
- Future delivery dates (`delivery_date > today IST`) are accepted regardless of submission time.
- Past delivery dates (`delivery_date < today IST`) are rejected.

## Local Setup

### 1. Backend (Django + MySQL)
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate  |  macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # Fill in SECRET_KEY and MySQL credentials
python manage.py migrate
python manage.py seed_annapoorna --password "<your-demo-password>" --with-history
python manage.py runserver
```

### 2. Frontend (React + Vite)
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

### 3. Automated Tests
```bash
cd backend
python manage.py test --verbosity=2
```

## GitHub Secrets for CI/CD Deployment
Configure the following repository secrets in GitHub before enabling auto-deploy on `main`:
- `RENDER_DEPLOY_HOOK_URL`: Render Deploy Hook URL for `annapoorna-tiffin-api`
- `VERCEL_TOKEN`, `VERCEL_ORG_ID`, `VERCEL_PROJECT_ID`: Vercel deployment credentials
- Optional CI MySQL overrides: `CI_DB_PASSWORD`, `CI_DB_ROOT_PASSWORD`, `DJANGO_TEST_SECRET_KEY`
=======
# di-sprint-shrinivas
 Annapoorna Tiffin Centre - lunch orders and kitchen counts

>>>>>>> origin/main
