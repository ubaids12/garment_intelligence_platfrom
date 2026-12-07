# Threadline frontend

The React application consumes the FastAPI endpoints and does not bundle demo
datasets.

The uploader accepts a `feedback` column or the Kaggle clothing dataset's
`Review Text` header. It also maps `Class Name` to `category`.

## Local development

1. Start the backend from the repository root with `DATABASE_URL` configured.
2. From this directory, install dependencies and start Vite:

   ```powershell
   npm install
   npm run dev
   ```

Vite serves the frontend on port 5173 and proxies `/api` requests to
`http://127.0.0.1:8000`.

For a separately hosted frontend, set `VITE_API_BASE_URL` to the API origin at
build time, and set `GARMENT_FRONTEND_ORIGINS` on the API to a comma-separated
list of allowed frontend origins.

## Checks

```powershell
npm run lint
npm run build
```
