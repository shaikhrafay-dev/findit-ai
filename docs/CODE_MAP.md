# FindIt AI — Code Map

Quick navigation guide to every file, module, constant, and function in the FindIt AI codebase.

## Directory Layout

```text
FindIt-AI/ (workspace root)
├── .streamlit/
│   └── config.toml               # Streamlit light theme settings
├── .gitignore                    # Excludes .venv, __pycache__, and data/*.db
├── app.py                        # Main Streamlit UI and page routing
├── config.py                     # Centralized constants, weights, thresholds, and options
├── database.py                   # SQLite schema initialization, inserts, and queries
├── matcher.py                    # Weighted heuristic + TF-IDF cosine similarity engine
├── requirements.txt              # Python package dependencies
├── README.md                     # Quick-start and free Streamlit deployment guide
├── data/
│   └── findit.db                 # Auto-generated SQLite database file
└── docs/
    ├── CODE_MAP.md               # This file
    ├── PROJECT_DOCUMENTATION.md  # Full project documentation (Markdown)
    └── PROJECT_DOCUMENTATION.docx# Full project documentation (Word format)
```

---

## File-by-File Symbol Reference

### 1. `config.py`
Central source of truth for configuration values so nothing is duplicated across modules.
- **Metadata:** `APP_NAME`, `APP_SUBTITLE`, `APP_ICON`
- **Database Paths:** `BASE_DIR`, `DATA_DIR`, `DATABASE_PATH`
- **UI Colors:** `THEME_COLORS` (dark navy `#0F2942`, clean white `#FFFFFF`, subtle blue `#2563EB`)
- **Form & Filter Options:** `ITEM_CATEGORIES`, `CAMPUS_LOCATIONS`, `COMMON_COLORS`
- **AI Matching Weights:** `MATCH_WEIGHTS` (`category: 25`, `color: 20`, `location: 15`, `date: 15`, `description: 25`)
- **Classification Thresholds:** `CONFIDENCE_THRESHOLDS` (`high: 75`, `medium: 50`)
- **Similarity Rules:** `DATE_SIMILARITY_RULES`, `PARTIAL_COLOR_MATCH_SCORE`, `PARTIAL_LOCATION_MATCH_SCORE`, `COLOR_GROUPS`
- **Dashboard & Privacy:** `RECENT_ITEMS_LIMIT`, `POSSIBLE_MATCH_MIN_SCORE`, `PRIVACY_NOTICE`

### 2. `database.py`
Manages the SQLite knowledge base (`data/findit.db`).
- `get_connection()`: Context manager that ensures `data/` exists, opens an SQLite connection with `sqlite3.Row`, commits on success, and always closes the handle.
- `initialize_database()`: Creates the `items` table if missing (starts empty).
- `insert_item(item_data)`: Validates required fields, prevents duplicate reports, and inserts new items.
- `get_all_items(report_type=None, category=None, search_query=None, limit=None)`: Queries items with optional filters.
- `get_item_by_id(item_id)`: Fetches one item record by primary key.
- `get_opposite_items(report_type)`: Returns `'found'` items for a `'lost'` report and vice versa.
- `get_dashboard_counts()`: Returns `total_items`, `lost_items`, and `found_items`.

### 3. `matcher.py`
Implements the explainable AI matching engine (Intelligent Agent + Heuristic Search + NLP + Classification).
- `score_category(cat_a, cat_b)`: Exact category rule (`1.0` or `0.0`) with explanation text.
- `score_color(color_a, color_b)`: Exact match (`1.0`), substring/color-family match (`PARTIAL_COLOR_MATCH_SCORE`), or `0.0`.
- `score_location(loc_a, loc_b)`: Exact match (`1.0`), shared keyword overlap (`PARTIAL_LOCATION_MATCH_SCORE`), or `0.0`.
- `score_date(date_a, date_b)`: Evaluates absolute day difference against `DATE_SIMILARITY_RULES`.
- `compute_description_similarities(target_description, candidate_descriptions)`: Uses Scikit-learn `TfidfVectorizer` and `cosine_similarity`, plus extracts overlapping keywords for explanations.
- `classify_match(score)`: Maps score `0–100` to `"High Match"`, `"Medium Match"`, or `"Low Match"`.
- `find_matches(target_item, candidate_items, min_score=0)`: Computes weighted scores, reasons, and factor breakdowns; returns matches sorted descending.
- `count_possible_match_pairs(lost_items, found_items, min_score=POSSIBLE_MATCH_MIN_SCORE)`: Counts all `(lost, found)` pairs scoring at least `min_score`.

### 4. `app.py`
Streamlit frontend and user workflow orchestration.
- `inject_custom_styles()`: Injects navy/white/blue CSS cards and status badges.
- `render_item_badges(item)`: Renders `LOST`/`FOUND` HTML badges.
- `render_match_card(match, show_contact=True)`: Displays match score, classification badge, bullet-point AI reasons, factor breakdown metrics, and privacy-protected contact details.
- `render_match_results_section(target_item)`: Runs `find_matches()` and renders ranked match cards with a Medium/High filter toggle.
- `render_dashboard_page()`: Renders the hero banner, 4 metric cards, and recently reported items.
- `render_report_form(report_type)`: Shared form handler for both `"lost"` and `"found"` items, including input validation and instant AI matching upon submission.
- `render_browse_page()`: Renders filters (Type, Category, Search), public item cards (without contact details), and the selected item's detail + AI match panel at the top of the page.
- `main()`: Configures Streamlit page, initializes the SQLite database, renders sidebar navigation, and dispatches to the active page.
