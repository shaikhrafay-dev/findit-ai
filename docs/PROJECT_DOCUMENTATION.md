# FindIt AI — Intelligent Campus Lost & Found System
## Complete Project Documentation

**Project Name:** FindIt AI  
**Project Type:** AI-Based Web Application  
**Course Context:** University Artificial Intelligence Project  
**Technologies:** Python, Streamlit, SQLite, Scikit-learn, Python Standard Libraries  

---

## 1. Project Title

**FindIt AI – Intelligent Campus Lost & Found System**

---

## 2. Introduction

Lost and found items are a daily challenge on university campuses. Students routinely misplace wallets, student ID cards, chargers, water bottles, calculators, keys, and textbooks across libraries, lecture halls, laboratories, and cafeterias. While fellow students often pick up these belongings to help return them, there is rarely an organized, searchable, and intelligent way to connect the person who lost an item with the person who found it.

**FindIt AI** addresses this gap with a clean, locally hosted web application built in Python and Streamlit. It stores lost and found reports in an SQLite knowledge base and uses an explainable AI matching engine combining weighted heuristic rules and basic Natural Language Processing (TF-IDF and cosine similarity) to rank likely matches and clearly explain why each match was suggested.

---

## 3. Problem Statement

On most campuses, lost and found announcements are posted informally in crowded WhatsApp groups, social media threads, or physical notice boards. This causes several problems:

1. **Buried Announcements:** New messages quickly push older lost or found posts out of view.
2. **Inconsistent Descriptions:** Two students may describe the exact same object differently (for example, *"Black Leather Wallet"* vs. *"Black Wallet with student ID pocket"*).
3. **Manual Searching:** Students must read through dozens of unrelated messages every day.
4. **Privacy Concerns:** Posting personal phone numbers or emails in public chat groups exposes student contact information to everyone.
5. **No Ranking or Guidance:** Existing chat threads cannot automatically compare attributes or tell a student which found item is most likely theirs.

---

## 4. Proposed Solution

**FindIt AI** provides a dedicated campus lost-and-found web application where students can:

- Submit structured **Lost Item** and **Found Item** reports through simple forms.
- Store all reports persistently in a local **SQLite** database (`data/findit.db`).
- Automatically run an **AI Matching Engine** whenever a report is submitted or inspected.
- View potential matches ranked from highest to lowest score (`0–100%`) along with **High**, **Medium**, or **Low** confidence labels.
- Read plain-English **AI Explanations** listing the exact reasons two reports matched (category, color, location, date proximity, and shared description keywords).
- Browse and filter public listings safely without exposing reporter contact details until a user views item details or match results, accompanied by a clear privacy notice.

---

## 5. Project Objectives

1. **Centralize Campus Lost & Found Reports:** Replace scattered chat announcements with one structured local web app.
2. **Automate Item Matching:** Compare lost reports against found reports (and vice versa) immediately upon submission or browsing.
3. **Ensure Explainability:** Show not just a numerical score, but exact factor breakdowns and human-readable reasons for every match.
4. **Demonstrate Core AI Concepts:** Apply Intelligent Agents, Knowledge-Based Systems, Heuristic Search, Rule-Based Classification, and Basic NLP in a way a university student can easily understand and present.
5. **Protect User Privacy:** Hide contact details from public browse cards and display them only in match/detail views with a privacy notice.
6. **Maintain Simplicity & Configurability:** Keep weights, thresholds, campus locations, and categories in one configuration file (`config.py`).

---

## 6. Scope of the Project

### Included in Scope
- Local or free Streamlit Community Cloud web interface built with Streamlit.
- Automatic empty SQLite database creation on first run.
- Lost item reporting form and Found item reporting form with validation and duplicate prevention.
- Weighted heuristic + TF-IDF cosine similarity matching engine.
- Dashboard with live summary metrics and recently reported items.
- Searchable and category-filterable Browse Items page with detailed match inspection.

### Out of Scope (Intentionally Excluded for Simplicity)
- User accounts, passwords, or OAuth login systems.
- Cloud hosting, external APIs, or paid services.
- Image recognition, deep neural networks, or trained machine learning classifiers.
- Real-time chat, email/SMS notifications, or payment/reward features.

---

## 7. Technologies and Tools Used

| Technology / Tool | Role in FindIt AI |
|---|---|
| **Python** | Core programming language for logic, data processing, and UI |
| **Streamlit** | Web frontend framework for forms, dashboard cards, sidebar navigation, and interactive views |
| **SQLite (`sqlite3`)** | Lightweight embedded relational database acting as the knowledge base |
| **Scikit-learn** | `TfidfVectorizer` and `cosine_similarity` for comparing item descriptions |
| **Python Standard Library** | `datetime`, `pathlib`, `html`, and `sqlite3` for dates, file paths, escaping, and storage |
| **VS Code** | Recommended code editor and development environment |

---

## 8. System Requirements

### Software Requirements
- **Operating System:** Windows 10/11, macOS, or Linux
- **Python:** Python 3.10 or newer
- **Packages:** `streamlit`, `scikit-learn` (and their standard dependencies installed via `requirements.txt`)
- **Browser:** Any modern web browser (Chrome, Edge, Firefox)

### Hardware Requirements
- **Processor:** Dual-core CPU or better
- **RAM:** 4 GB minimum (8 GB recommended)
- **Storage:** 300 MB free disk space for Python virtual environment and packages

---

## 9. Main Features and Their Descriptions

### A. Dashboard (`render_dashboard_page` in `app.py`)
- Displays four summary cards: **Total Reported Items**, **Total Lost Items**, **Total Found Items**, and **Possible Matches (50%+)**.
- Lists **Recently Reported Items** (up to `RECENT_ITEMS_LIMIT`, default 6) with Lost/Found badges—without exposing contact details.

### B. Report Lost Item (`render_report_form("lost")` in `app.py`)
- Collects Item Name, Item Category, Color (with custom input if `"Other"`), Brand (optional), Location Lost, Date Lost, Description, Student Name, and Contact Information.
- Validates required fields and prevents duplicate reports.
- Saves the record to SQLite and immediately displays ranked **Found Item** matches with explanations.

### C. Report Found Item (`render_report_form("found")` in `app.py`)
- Uses the same unified form helper configured for `"found"` items, asking for Finder's Name and Location/Date Found.
- Saves the record and immediately searches all **Lost Items** for possible matches.

### D. AI Matching System (`matcher.py`)
- Compares Lost items only against Found items (and Found items only against Lost items).
- Evaluates five weighted factors summing to 100%, computes a heuristic score (`0–100`), classifies confidence (`High Match`, `Medium Match`, `Low Match`), and sorts results in descending order.

### E. Explainable Matching Results (`render_match_card` in `app.py`)
- Shows each candidate's score, confidence badge, item summary, bullet-point reasons (*Why it matched*), and an expandable **Score Breakdown & Contact Info** panel with per-factor scores and privacy notice.

### F. Browse Items (`render_browse_page` in `app.py`)
- Allows users to view All, Lost, or Found items, filter by Category, and search by Item Name or Brand.
- Hides contact details on public listing cards; reveals contact info only inside the **Details & Matches** view at the top of the page with `PRIVACY_NOTICE`.

---

## 10. How the System Works

1. When `app.py` starts, `initialize_database()` ensures `data/findit.db` and the `items` table exist (starting clean and empty on first run).
2. On the **Dashboard**, `get_dashboard_counts()` queries total, lost, and found counts, while `count_possible_match_pairs()` counts all `(lost, found)` pairs scoring at least `50%`.
3. When a user submits a Lost or Found form, `insert_item()` validates non-empty required inputs, checks for duplicates, and inserts the row into SQLite.
4. Immediately after submission—or when clicking **Details & Matches** on Browse Items—`get_opposite_items()` fetches all opposite-type records and passes them to `find_matches()`.
5. `find_matches()` computes all 5 factor scores, constructs human-readable explanations, classifies each match, and renders them from highest score to lowest.

---

## 11. AI Concepts Implemented

FindIt AI demonstrates five foundational AI course concepts without overclaiming neural networks or trained classifiers:

1. **Intelligent Agents:**  
   The matching engine in `matcher.py` behaves as a goal-directed software agent: it perceives a newly submitted or selected item report, queries the environment (opposite-type reports in SQLite), evaluates candidate states using a utility/scoring function, and outputs ranked recommendations with explanations.

2. **Knowledge-Based System:**  
   The SQLite database (`data/findit.db`) acts as a structured knowledge base storing facts about lost and found objects (attributes, timestamps, locations, descriptions, and reporter contacts).

3. **Heuristic Search:**  
   Instead of blind exact-string lookup, `find_matches()` performs a heuristic evaluation across opposite-type records using weighted domain rules (`MATCH_WEIGHTS` in `config.py`) to estimate how likely two reports describe the same physical item.

4. **Rule-Based Classification:**  
   `classify_match()` categorizes every heuristic score (`0–100`) into transparent decision bands using `CONFIDENCE_THRESHOLDS`:
   - **High Match:** `75–100%`
   - **Medium Match:** `50–74%`
   - **Low Match:** `0–49%` (Below `50%`)  
   *(Note: These are heuristic match scores designed for ranking and explanation, not statistically calibrated probabilities.)*

5. **Natural Language Processing (Basic):**  
   `compute_description_similarities()` converts free-text descriptions into numerical TF-IDF (Term Frequency–Inverse Document Frequency) vectors using Scikit-learn's `TfidfVectorizer` and measures angle similarity using `cosine_similarity`. Shared non-stopword terms are also extracted to explain keyword overlap.

---

## 12. AI Matching Algorithm and Its Weight Distribution

Each candidate pair `(target_item, candidate_item)` is scored out of **100** using five weighted factors defined in `MATCH_WEIGHTS` (`config.py`):

| Matching Factor | Weight | Scoring Rule |
|---|---:|---|
| **Item Category** | **25%** | `1.0` if categories match exactly (case-insensitive); `0.0` otherwise (`score_category`). |
| **Item Color** | **20%** | `1.0` for exact color match; `0.6` (`PARTIAL_COLOR_MATCH_SCORE`) if one color contains the other or both belong to the same family in `COLOR_GROUPS`; `0.0` otherwise (`score_color`). |
| **Location** | **15%** | `1.0` for exact campus location match; `0.6` (`PARTIAL_LOCATION_MATCH_SCORE`) if location names share meaningful keywords; `0.0` otherwise (`score_location`). |
| **Date Similarity** | **15%** | Absolute day difference `days_diff` evaluated via `DATE_SIMILARITY_RULES`: `0` days → `1.0`; `1–2` days → `0.85`; `3–5` days → `0.60`; `6–10` days → `0.30`; `>10` days → `0.0` (`score_date`). |
| **Description Similarity** | **25%** | TF-IDF cosine similarity (`0.0` to `1.0`) computed with Scikit-learn across the target and candidate descriptions (`compute_description_similarities`). |
| **Total** | **100%** | `total_score = round(sum(factor_subscore * weight))` |

### Worked Example Formula
$$\text{Total Score} = \text{round}(25 s_{\text{cat}} + 20 s_{\text{color}} + 15 s_{\text{loc}} + 15 s_{\text{date}} + 25 s_{\text{desc}})$$

If two items have the same category (`1.0 × 25 = 25`), same color (`1.0 × 20 = 20`), same location (`1.0 × 15 = 15`), 1 day apart (`0.85 × 15 = 12.75`), and TF-IDF description similarity `0.60` (`0.60 × 25 = 15.0`), the final score is `round(25 + 20 + 15 + 12.75 + 15.0) = 88%` → **High Match**.

---

## 13. System Architecture and Data Flow

```text
+-------------------------------------------------------------------+
|                  Streamlit Web Interface (app.py)                 |
|  [Dashboard]   [Report Lost]   [Report Found]   [Browse Items]    |
+------------------------------+------------------------------------+
                               |
          +--------------------+--------------------+
          v                                         v
+------------------------+             +----------------------------+
|  SQLite Knowledge Base |             |   AI Matching Engine       |
|  (database.py)         | ----------> |   (matcher.py)             |
|  data/findit.db        |  opposite   |   - Category/Color/Loc/Date|
|  - items table         |   records   |   - TF-IDF + Cosine Sim.   |
+------------------------+             |   - Weighted Ranking       |
                                       |   - Explanations           |
                                       +----------------------------+
                                                    ^
                                                    |
                                       +----------------------------+
                                       |  config.py                 |
                                       |  Weights, Thresholds, UI   |
                                       +----------------------------+
```

---

## 14. Database Structure and Explanation

The SQLite database is stored at `data/findit.db` and contains one table named **`items`**:

| Column | SQLite Type | Constraints | Description |
|---|---|---|---|
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Unique report ID |
| `report_type` | `TEXT` | `NOT NULL`, `'lost'` or `'found'` | Distinguishes lost vs. found reports |
| `item_name` | `TEXT` | `NOT NULL` | Short title of the item |
| `category` | `TEXT` | `NOT NULL` | Category from `ITEM_CATEGORIES` |
| `color` | `TEXT` | `NOT NULL` | Primary color of the item |
| `brand` | `TEXT` | `DEFAULT ''` | Optional brand name |
| `location` | `TEXT` | `NOT NULL` | Campus building or area |
| `item_date` | `TEXT` | `NOT NULL` | Date lost or found (`YYYY-MM-DD`) |
| `description` | `TEXT` | `NOT NULL` | Detailed physical description |
| `reporter_name` | `TEXT` | `NOT NULL` | Student name or Finder's name |
| `contact_info` | `TEXT` | `NOT NULL` | Email or phone (shown only in details/matches) |
| `created_at` | `TEXT` | `NOT NULL` | ISO timestamp when saved |

---

## 15. Complete Project Folder Structure

```text
FindIt-AI/
│
├── .streamlit/
│   └── config.toml
├── .gitignore
├── app.py
├── database.py
├── matcher.py
├── config.py
├── requirements.txt
├── README.md
│
├── data/
│   └── findit.db
│
└── docs/
    ├── PROJECT_DOCUMENTATION.md
    ├── PROJECT_DOCUMENTATION.docx
    └── CODE_MAP.md
```

---

## 16. File-by-File Code Explanation

- **`config.py`:** Holds all editable constants (`APP_NAME`, `THEME_COLORS`, `ITEM_CATEGORIES`, `CAMPUS_LOCATIONS`, `COMMON_COLORS`, `MATCH_WEIGHTS`, `CONFIDENCE_THRESHOLDS`, `DATE_SIMILARITY_RULES`, `COLOR_GROUPS`, `PRIVACY_NOTICE`).
- **`database.py`:** Provides `get_connection()`, `initialize_database()`, `insert_item()` (with required-field validation and duplicate prevention), `get_all_items()`, `get_item_by_id()`, `get_opposite_items()`, and `get_dashboard_counts()`.
- **`matcher.py`:** Implements `score_category()`, `score_color()`, `score_location()`, `score_date()`, `compute_description_similarities()` (using `TfidfVectorizer` + `cosine_similarity`), `classify_match()`, `find_matches()`, and `count_possible_match_pairs()`.
- **`app.py`:** Implements the Streamlit frontend (`main()`, `inject_custom_styles()`, `render_dashboard_page()`, `render_report_form()`, `render_browse_page()`, `render_match_results_section()`, `render_match_card()`, and `render_item_badges()`).
- **`.streamlit/config.toml`:** Enforces the clean light theme with `#2563EB` blue primary accents and `#F8FAFC` light background.

---

## 17. How to Install, Run, and Deploy Free on Streamlit

### Run Locally
1. **Install Python:** Download and install Python 3.10+ from python.org (ensure *Add Python to PATH* is checked on Windows).
2. **Open in VS Code:** Open the project root folder in Visual Studio Code and open the integrated terminal.
3. **Create and Activate a Virtual Environment:**
   - **Windows (PowerShell):**
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
   - **macOS / Linux:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```
4. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
5. **Run the Application:**
   ```bash
   streamlit run app.py
   ```
6. Open the local URL shown in the terminal (typically `http://localhost:8501`). The SQLite database (`data/findit.db`) is created empty automatically on first launch.

### Deploy Free on Streamlit Community Cloud
1. Push this repository to GitHub (`git remote add origin <repo-url>` and `git push -u origin main`).
2. Visit `https://share.streamlit.io` and sign in with GitHub.
3. Click **Create app**, choose your repository and `main` branch, and set the main file path to `app.py`.
4. Click **Deploy** to publish a free live URL (`https://<your-app>.streamlit.app`). *(Note: Streamlit Cloud uses an ephemeral filesystem, so `data/findit.db` persists while the container is active and resets on full container reboots.)*

---

## 18. How to Test the Application

Follow this checklist to verify all requirements:

1. **Dashboard Verification:** Launch `streamlit run app.py` and verify the 4 metric cards (`Total Reported Items`, `Total Lost Items`, `Total Found Items`, `Possible Matches (50%+)`) and recent items section appear without errors.
2. **Submit Lost Item:** Go to **Report Lost Item**, submit a report (e.g., *"Black Leather Wallet"*), and verify the confirmation message and ranked Found matches appear immediately.
3. **Submit Matching Found Item:** Go to **Report Found Item**, submit a matching report, and verify the High Match (`75–100%`) score and explanation reasons appear.
4. **Sensitivity Check:** Test changing color, location, date gap, and description text; verify that exact matches score higher than partial/different attributes and that results are sorted in descending score order.
5. **Classification Check:** Verify High (`75–100%`), Medium (`50–74%`), and Low (`<50%`) badges display accurately when viewing matches.
6. **Browse, Search & Filter:** Go to **Browse Items**, switch between `All Items`, `Lost Items`, and `Found Items`, filter by Category, search by Item Name, verify contact info is hidden on public cards, and click **Details & Matches** to verify contact info + privacy notice appear.
7. **Validation & Duplicate Handling:** Submit the form with empty required fields to verify clear `st.error` messages; submit the exact same report twice to verify duplicate prevention.
8. **Persistence Across Restarts:** Stop Streamlit (`Ctrl+C`), restart `streamlit run app.py`, and confirm newly submitted records remain in SQLite.

---

## 19. Sample Input and Expected Output

### Example Scenario

**Step 1 — Student A Reports a Lost Item:**
- **Item Name:** `Black Bifold Wallet`
- **Category:** `Wallets & IDs`
- **Color:** `Black`
- **Brand:** `Fossil`
- **Location:** `Main Library`
- **Date:** Today's date
- **Description:** `Black leather bifold wallet with university student ID card, metro pass, and silver zipper pocket.`
- **Student Name:** `Sara Ali`
- **Contact Information:** `sara.ali@campus.edu`

**Step 2 — Student B Reports a Found Item:**
- **Item Name:** `Black Leather Wallet`
- **Category:** `Wallets & IDs`
- **Color:** `Black`
- **Brand:** `Fossil`
- **Location:** `Main Library`
- **Date:** Today's date
- **Description:** `Found a black leather bifold wallet on the second floor of the Main Library with a student ID card and silver zipper.`
- **Finder's Name:** `Bilal Hassan`
- **Contact Information:** `bilal.hassan@campus.edu`

**Expected Output:**
- **Classification:** `High Match` (Score around `88–95%`, depending on exact TF-IDF corpus weights)
- **Displayed Explanation Reasons:**
  - `Same item category (Wallets & IDs).`
  - `Same color (Black).`
  - `Both reported near Main Library.`
  - `Reported on the same date.`
  - `Descriptions have similar keywords (bifold, card, leather, student).`
- **Actionable Result:** Sara's and Bilal's contact details appear inside the expandable details panel along with the Privacy Notice so they can safely coordinate return of the wallet.

---

## 20. Limitations of the Project

1. **Text-Only Matching:** Does not compare uploaded photos of lost/found objects.
2. **Bag-of-Words Semantics:** TF-IDF compares exact word stems/tokens rather than deep synonyms (e.g., `"spectacles"` vs. `"eyeglasses"` without shared words).
3. **No User Authentication:** Anyone using the local demo can submit reports; there is no campus SSO or verification workflow for claiming items.
4. **Heuristic Scoring:** Match percentages are transparent heuristic scores, not statistically learned probabilities.
5. **Single-File Local Database:** SQLite is ideal for campus demos and small deployments, not high-concurrency multi-server production traffic.

---

## 21. Future Improvements

1. **Image Similarity Matching:** Allow optional photo uploads and compare visual features.
2. **Synonym & Lemmatization Support:** Expand basic NLP preprocessing with domain synonyms (e.g., *backpack/rucksack*, *glasses/spectacles*).
3. **Claim Status Workflow:** Mark items as `Claimed / Returned` once the owner receives their belonging.
4. **Campus Email Authentication & Alerts:** Notify students automatically when a new `High Match` is submitted.
5. **Admin Moderation Panel:** Allow campus security or student affairs staff to verify high-value items.

---

## 22. Conclusion

**FindIt AI** demonstrates how straightforward, transparent AI techniques—an SQLite knowledge base, weighted heuristic search, rule-based classification, and TF-IDF cosine similarity—can solve a real everyday campus problem. Because every weight, rule, and explanation is inspectable in clean Python code, the system is easy to run, easy to customize, and easy to defend in an AI course presentation.

---

## Code File References

| Feature | File | Actual Symbols / Code Sections | What to Customize |
|---|---|---|---|
| Main application and navigation | `app.py` | `main()`, `inject_custom_styles()` | Sidebar navigation, page layout, CSS styling |
| Dashboard metrics & overview | `app.py` | `render_dashboard_page()` | Metric cards, recent items count, system summary |
| Lost & Found submission forms | `app.py` | `render_report_form(report_type)` | Form inputs, validation rules, submission flow |
| Browse, search, & privacy view | `app.py` | `render_browse_page()`, `render_match_card()` | Filters, card fields, contact info visibility |
| Database operations | `database.py` | `initialize_database()`, `insert_item()`, `get_all_items()` | Table columns, duplicate checks, SQL queries |
| AI matching algorithm | `matcher.py` | `find_matches()`, `score_category()`, `score_color()`, `score_location()`, `score_date()`, `compute_description_similarities()` | Factor comparison rules and NLP pipeline |
| Match classification | `matcher.py` | `classify_match()` | Score-to-label mapping |
| Matching weights | `config.py` | `MATCH_WEIGHTS` | Change factor percentages (keep sum = 100) |
| Match confidence levels | `config.py` | `CONFIDENCE_THRESHOLDS` | Change High (`75`) and Medium (`50`) cutoffs |
| Categories, locations, & colors | `config.py` | `ITEM_CATEGORIES`, `CAMPUS_LOCATIONS`, `COMMON_COLORS`, `COLOR_GROUPS` | Add or remove campus dropdown options |

---

## Customization Guide

Below is the exact location to modify for every common customization:

1. **Project Name and Application Title:**  
   Edit `APP_NAME`, `APP_SUBTITLE`, and `APP_ICON` in `config.py`.
2. **UI Colors and Styles:**  
   Edit `THEME_COLORS` in `config.py`, `[theme]` in `.streamlit/config.toml`, and CSS classes inside `inject_custom_styles()` in `app.py`.
3. **Dashboard Headings and Labels:**  
   Edit the hero banner text and metric labels (`metrics` list) inside `render_dashboard_page()` in `app.py`.
4. **Item Categories:**  
   Add, remove, or reorder strings in `ITEM_CATEGORIES` inside `config.py`.
5. **University Locations:**  
   Update `CAMPUS_LOCATIONS` inside `config.py` to match your own university buildings.
6. **Matching Percentages (Weights):**  
   Update `MATCH_WEIGHTS` in `config.py` (`category`, `color`, `location`, `date`, `description`). Keep the five values summing to `100`.
7. **Match Confidence Thresholds:**  
   Update `CONFIDENCE_THRESHOLDS["high"]` (default `75`) and `CONFIDENCE_THRESHOLDS["medium"]` (default `50`) in `config.py`. Also update `POSSIBLE_MATCH_MIN_SCORE` if you want the Dashboard counter to use a different cutoff.
8. **Database Fields:**
   Update the `CREATE TABLE IF NOT EXISTS items` statement in `initialize_database()` and the `INSERT` / duplicate-check queries in `insert_item()` inside `database.py`, then add corresponding form fields in `render_report_form()` inside `app.py` (delete old `data/findit.db` if adding columns).
9. **Matching Rules:**
   Adjust `DATE_SIMILARITY_RULES`, `PARTIAL_COLOR_MATCH_SCORE`, `PARTIAL_LOCATION_MATCH_SCORE`, and `COLOR_GROUPS` in `config.py`, or edit `score_category()`, `score_color()`, `score_location()`, `score_date()`, and `compute_description_similarities()` in `matcher.py`.

---

## Project Demonstration Guide (2–3 Minutes)

1. **(30 sec) Dashboard:** Explain the campus WhatsApp lost-and-found problem and show the live metrics (`Total Reported Items`, `Total Lost Items`, `Total Found Items`, `Possible Matches (50%+)`).
2. **(45 sec) Live Lost & Found Submission:** Open **Report Lost Item** and submit a `Black Wallet` lost near `Main Library`, then open **Report Found Item** and submit a matching `Black Wallet` found near `Main Library`.
3. **(60 sec) Explainable AI Results:** Point out the ranked `High Match`, `Medium Match`, and `Low Match` results, bullet-point explanations, and expandable **Score Breakdown & Contact Info** with the Privacy Notice, plus privacy-protected filtering in **Browse Items**.
4. **(15 sec) Wrap-Up:** Briefly note current limitations (text-only matching, ephemeral SQLite storage on free cloud hosting) and future extensions (photo matching, external database, email alerts).
