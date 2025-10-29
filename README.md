# BigProj — Food Products Analysis

A small Flask-based project to analyze a MongoDB collection of global food products. The app provides aggregation utilities (originally MapReduce) and a simple frontend with charts and a chatbot-style assistant that can return the top brands, categories, and countries from the dataset.

This README explains how to set up the project locally, run the analysis scripts and server, and push the repository to GitHub.

---

## Features

- Aggregation scripts (replaced older MapReduce) to find top brands, categories, and countries.
- Flask server (`app.py`) that exposes:
  - `GET /` → serves `templates/index.html` (UI)
  - `POST /run_analysis` → accepts `{ "type": "brands"|"categories"|"countries" }` and returns JSON array of `{ name, count }`
  - `POST /chat` → accepts `{ "message": "..." }` and returns `{ "reply": "..." }` (keyword-based assistant delegating to analysis functions)
- Frontend includes Chart.js visualizations and a small chatbot UI.

## Requirements

- Python 3.10+ (the workspace used Python 3.13 during development)
- MongoDB (Atlas or local) with access to the `fooddata.foodproducts` collection
- Python packages: `flask`, `pymongo`

You can install the required packages with pip:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install flask pymongo
```

If you prefer, create a `requirements.txt` with:

```
flask
pymongo
```

and run:

```powershell
pip install -r requirements.txt
```

## Configuration

The app looks for a MongoDB connection string in the `MONGODB_URI` environment variable. If not set, a fallback connection string may be present in `app.py` (development only). For production, set `MONGODB_URI` explicitly.

Example (PowerShell):

```powershell
$env:MONGODB_URI = "your-mongodb-connection-uri"
```

Do NOT commit your secrets to Git.

## Running the analysis scripts

The repository contains scripts that compute the top items with MongoDB aggregation pipelines:

- `mapreduce_top_brands.py`
- `mapreduce_top_categories.py`
- `mapreduce_top_countries.py`

Run any script directly from the project root:

```powershell
python mapreduce_top_brands.py
python mapreduce_top_categories.py
python mapreduce_top_countries.py
```

They print the top N results to stdout.

## Running the web server (Flask)

Start the server:

```powershell
python app.py
```

The server listens on `http://127.0.0.1:5000/` by default. Open that URL in your browser to use the UI and chatbot.

## API Endpoints (examples)

- Run analysis (brands):

```powershell
curl -X POST http://127.0.0.1:5000/run_analysis -H "Content-Type: application/json" -d '{"type":"brands"}'
```

- Chat (ask for top brands):

```powershell
curl -X POST http://127.0.0.1:5000/chat -H "Content-Type: application/json" -d '{"message":"Top brands"}'
```

Responses are JSON.

## Frontend

The UI is in `templates/index.html`. It uses Chart.js from a CDN and the above endpoints to fetch data. The chatbot is a simple client UI that posts to `/chat` and displays the server reply.

## Security & Notes

- Remove or replace any hard-coded credentials in `app.py` before publishing. Use `MONGODB_URI` environment variable.
- The Flask server runs in debug mode in development — do not expose that to the public internet.

## Git: add, commit, push to GitHub

1. Create a repository on GitHub (e.g., `https://github.com/<username>/<repo>.git`).
2. From the project root, initialize and push:

```powershell
git init
git add .
git commit -m "Initial commit: Food products analysis webapp"
git branch -M main
git remote add origin https://github.com/<your-username>/<your-repo>.git
git push -u origin main
```

Replace `<your-username>` and `<your-repo>` with your GitHub account and repository name.

Recommended `.gitignore` entries (create `.gitignore` in repo root):

```
# Python
.venv/
__pycache__/
*.pyc

# IDE
.vscode/
*.suo
*.user
```

## Contributing

If you want help improving the UX (e.g., richer `/chat` structured responses, inline chat tables/charts, more robust error handling), open an issue or a PR.

## License

Add a license file if you plan to make this public (MIT is a simple permissive choice). Example `LICENSE` content for MIT is widely available.

---

If you'd like, I can also:

- Create a `requirements.txt` and `.gitignore` file in the repo now.
- Replace any hard-coded MongoDB URI with an explicit instruction and exit early if `MONGODB_URI` is missing.
- Provide a small script to run a headless UI test that verifies the analysis UI and chatbot.

Tell me what else you want automated and I'll add it.
