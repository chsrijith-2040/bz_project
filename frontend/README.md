# NearestPlaceFinder – UI

A React + Vite frontend for the NearestPlaceFinder academic project.

## Included

- Responsive dashboard
- Query X/Y and K inputs
- Grid-based and brute-force method selection
- Clearly labelled mock/demo mode
- Nearest-location result cards
- Coordinate-plane visualization
- Performance panel (real API metrics only)
- API service separated from UI components
- Loading, validation and error states

## Requirements

- Node.js 18 or newer
- npm
- VS Code (recommended)

## Run locally

```bash
npm install
cp .env.example .env
npm run dev
```

On Windows PowerShell, copy the environment template with:

```powershell
Copy-Item .env.example .env
```

Open the local URL printed by Vite, usually http://localhost:5173.

## Mock mode

The default `.env.example` sets `VITE_USE_MOCK=true`. The UI uses the sample points W, X, Y, Z and Q. This is demonstration data only; it does not implement the team's grid algorithm or represent benchmark measurements.

For query (4,4), K=2, the sample nearest results are X at distance 1 and W at approximately 4.24.

## Connect the team's backend

1. Set `VITE_USE_MOCK=false` in `.env`.
2. Set `VITE_API_URL` to the backend base URL, for example `http://localhost:5000`.
3. Confirm the endpoint and request/response shape with the backend teammate.
4. Update `src/services/api.js` if the team's endpoint or schema differs.
5. Restart the Vite development server after changing `.env`.

The initial proposed endpoint is `POST /api/nearest`, with request:

```json
{
  "query": { "x": 4, "y": 4 },
  "k": 2,
  "method": "grid"
}
```

Expected response shape:

```json
{
  "success": true,
  "method": "grid",
  "results": [
    { "id": "X", "x": 3, "y": 4, "distance": 1 }
  ],
  "executionTimeMs": 0.45,
  "distanceCalculations": 2,
  "indexBuildTimeMs": 0.12
}
```

This is a suggested contract, not a claim about the existing backend. Agree on the actual contract before integration.

## Build

```bash
npm run build
npm run preview
```

The production files are generated in `dist/`.

## Deployment

Deploy the frontend directory/repository to Vercel or Netlify using:

- Build command: `npm run build`
- Output directory: `dist`
- Environment variables:
  - `VITE_API_URL`: actual backend base URL
  - `VITE_USE_MOCK`: `false`

Ensure the backend permits requests from the deployed frontend origin (CORS). Do not put secrets in `VITE_` variables because frontend variables are visible in the browser.

## Important project notes

- The frontend does not implement KNN or the grid spatial index.
- The UI does not fabricate benchmark values. Performance fields show only when supplied by the API.
- The coordinate plot uses abstract X/Y coordinates, not latitude/longitude.
- Confirm API field names, method names and endpoint with teammates.
