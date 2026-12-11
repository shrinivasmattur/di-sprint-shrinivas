# Deploying to Render and Vercel

The backend and frontend deploy separately. The backend needs a persistent MySQL database; the frontend calls the backend using `VITE_API_BASE_URL`.

## 1. Configure and deploy the backend on Render

Create or connect the backend web service using `render.yaml`. The service root is `backend`; its build command installs dependencies, applies migrations, and collects static files.

Before deploying, configure these environment variables on the Render service:

| Variable | Value |
| --- | --- |
| `SECRET_KEY` | A strong secret value (the Render blueprint can generate one) |
| `DEBUG` | `False` |
| `DB_ENGINE` | `mysql` |
| `DB_NAME` | Production database name |
| `DB_USER` | Production database user |
| `DB_PASSWORD` | Production database password |
| `DB_HOST` | Production MySQL host |
| `DB_PORT` | MySQL port, usually `3306` |
| `ALLOWED_HOSTS` | Render backend hostname, without `https://` |
| `CORS_ALLOWED_ORIGINS` | Vercel site origin, including `https://` |
| `CSRF_TRUSTED_ORIGINS` | Vercel site origin, including `https://` |
| `TIME_ZONE` | `Asia/Kolkata` |

Set `DB_SSL_CA` if your MySQL provider requires a CA certificate. Use a persistent external MySQL database; do not use SQLite for production. The Render blueprint has `autoDeploy: false`, so start a deploy manually after configuring the service.

After deployment, create a Django administrator in the Render service Shell, from the `backend` directory:

```text
python manage.py createsuperuser
```

Open `https://<render-backend-host>/admin/` to manage users. Create an owner account by setting its role to **Owner / Admin**. An office record and its login are separate: create the office in the owner dashboard (or Django Admin), then add a user with role **Office Coordinator** and assign that office.

## 2. Configure and deploy the frontend on Vercel

Set the Vercel project root directory to `frontend`, build command to `npm run build`, and output directory to `dist`. The included `vercel.json` rewrites frontend routes to the app entry point.

Set this environment variable for the Vercel deployment:

| Variable | Value |
| --- | --- |
| `VITE_API_BASE_URL` | `https://<render-backend-host>` |

Use the backend origin only: do not append `/api` or a trailing path. Production builds fail with a clear error if this variable is missing, points to localhost, or includes a path. Redeploy Vercel after setting or changing it.

## 3. Data and environment notes

- Local development data is separate from the production database; it is not copied by deployment.
- Render migrations update the database schema but do not create production users or copy local records.
- Keep database credentials and `SECRET_KEY` in Render environment variables; do not commit them to the repository.
