# FindIt AI — Intelligent Campus Lost & Found System

**FindIt AI** is a beginner-friendly AI web application built with Python, Streamlit, SQLite, and Scikit-learn. It helps university students report lost and found belongings, automatically searches for potential matches across opposite report types, ranks matches with heuristic scores (`0–100%`), and explains why each match was suggested.

## Key Features

- **Dashboard:** Shows live counts for total, lost, found, and possible match items along with recently reported items.
- **Report Lost / Found Items:** Clean validated forms that prevent duplicates and immediately run the AI matcher upon submission.
- **Explainable AI Matching Engine:** Combines weighted heuristic rules (Category `25%`, Color `20%`, Location `15%`, Date Proximity `15%`) with Scikit-learn TF-IDF & cosine similarity (Description `25%`).
- **Confidence Classification:** Labels results as **High Match (75–100%)**, **Medium Match (50–74%)**, or **Low Match (<50%)**.
- **Privacy-Aware Browsing:** Search and filter all lost/found listings without exposing reporter contact details on public cards; contact info is displayed only inside item details or match views with a privacy notice.

## Project Structure

```text
├── .streamlit/config.toml        # Light theme configuration
├── .gitignore                    # Excludes venv, cache, and local DB files
├── app.py                        # Streamlit web interface
├── config.py                     # Centralized weights, thresholds, colors, and options
├── database.py                   # SQLite database initialization and queries
├── matcher.py                    # Weighted heuristic + TF-IDF cosine similarity engine
├── requirements.txt              # Python dependencies
├── README.md                     # Project overview, run & deployment guide
├── data/
│   └── findit.db                 # Auto-generated SQLite database (created on startup)
└── docs/
    ├── CODE_MAP.md               # Quick code navigation guide
    ├── PROJECT_DOCUMENTATION.md  # Full documentation (Markdown)
    └── PROJECT_DOCUMENTATION.docx# Full documentation (Word format)
```

## Run Locally

1. **Install Python** (3.10 or newer) and open this folder in **VS Code**.
2. **Create and activate a virtual environment:**
   - Windows (PowerShell):
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
   - macOS / Linux:
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```
3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Run the application:**
   ```bash
   streamlit run app.py
   ```
5. Open the local URL shown in your terminal (default: `http://localhost:8501`). The SQLite database (`data/findit.db`) initializes automatically on first launch.

## Deploy Free on Streamlit Community Cloud

1. **Push this project to GitHub:**
   Create a new GitHub repository, then run in your terminal:
   ```bash
   git remote add origin https://github.com/<your-username>/<your-repo>.git
   git push -u origin main
   ```
2. **Open Streamlit Community Cloud:**
   Go to [share.streamlit.io](https://share.streamlit.io) and sign in with your GitHub account.
3. **Create a new app:**
   - Click **Create app** -> **Yup, I have an app** (or **Deploy a public app from GitHub**).
   - **Repository:** `<your-username>/<your-repo>`
   - **Branch:** `main`
   - **Main file path:** `app.py`
4. **Click Deploy:** Streamlit Cloud installs `requirements.txt` automatically and gives you a free public `https://<your-app>.streamlit.app` URL.

> **Note on SQLite in Cloud Hosting:** Streamlit Community Cloud uses an ephemeral container filesystem. Your submitted items stay stored in `data/findit.db` while the app container is active, but the database resets to empty if the app sleeps/rebuilds.

## Documentation

- [Project Documentation (Markdown)](docs/PROJECT_DOCUMENTATION.md)
- [Project Documentation (Word)](docs/PROJECT_DOCUMENTATION.docx)
- [Code Map](docs/CODE_MAP.md)
