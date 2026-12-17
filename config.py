"""Central configuration for FindIt AI."""

from pathlib import Path

# Application metadata
APP_NAME = "FindIt AI"
APP_SUBTITLE = "Intelligent Campus Lost & Found System"
APP_ICON = "🔍"

# File and database paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATABASE_PATH = DATA_DIR / "findit.db"

# Light theme palette: dark navy, clean white, and subtle blue accents
THEME_COLORS = {
    "navy": "#0F2942",
    "navy_light": "#1E3A5F",
    "accent_blue": "#2563EB",
    "accent_soft": "#EFF6FF",
    "background": "#F8FAFC",
    "card_bg": "#FFFFFF",
    "border": "#E2E8F0",
    "text_primary": "#0F172A",
    "text_muted": "#475569",
    "high_bg": "#DCFCE7",
    "high_text": "#166534",
    "medium_bg": "#FEF3C7",
    "medium_text": "#92400E",
    "low_bg": "#F1F5F9",
    "low_text": "#475569",
}

# Dropdown options for lost/found forms and browsing filters
ITEM_CATEGORIES = [
    "Electronics",
    "Wallets & IDs",
    "Keys",
    "Bags & Backpacks",
    "Books & Stationery",
    "Clothing & Accessories",
    "Water Bottles & Umbrellas",
    "Other",
]

CAMPUS_LOCATIONS = [
    "Main Library",
    "Engineering Building",
    "Science Block",
    "Student Center / Cafeteria",
    "Computer Lab",
    "Lecture Hall A",
    "Sports Complex",
    "Campus Bus Stop",
    "Parking Lot",
    "Hostel / Dormitory",
    "Other",
]

COMMON_COLORS = [
    "Black",
    "White",
    "Silver / Gray",
    "Blue",
    "Navy Blue",
    "Red",
    "Green",
    "Brown",
    "Yellow / Gold",
    "Pink / Purple",
    "Multicolor",
    "Other",
]

# Weighted heuristic matching algorithm weights (must sum to 100)
MATCH_WEIGHTS = {
    "category": 25,
    "color": 20,
    "location": 15,
    "date": 15,
    "description": 25,
}

# Match confidence level thresholds (score out of 100)
CONFIDENCE_THRESHOLDS = {
    "high": 75,    # 75 - 100%
    "medium": 50,  # 50 - 74%
}

# Rule-based date similarity mapping: (max_days_difference, normalized_score)
DATE_SIMILARITY_RULES = [
    (0, 1.0),
    (2, 0.85),
    (5, 0.60),
    (10, 0.30),
]

# Partial match scores for color and location rules
PARTIAL_COLOR_MATCH_SCORE = 0.60
PARTIAL_LOCATION_MATCH_SCORE = 0.60

# Color families used to recognize closely related color descriptions
COLOR_GROUPS = {
    "blue": {"blue", "navy", "navy blue", "dark blue", "light blue", "sky blue"},
    "gray": {"gray", "grey", "silver", "silver / gray", "charcoal"},
    "brown": {"brown", "tan", "beige", "khaki", "leather"},
    "red": {"red", "maroon", "burgundy", "crimson"},
    "yellow": {"yellow", "gold", "yellow / gold"},
    "pink": {"pink", "purple", "violet", "pink / purple", "magenta"},
}

# Dashboard and privacy settings
RECENT_ITEMS_LIMIT = 6
POSSIBLE_MATCH_MIN_SCORE = CONFIDENCE_THRESHOLDS["medium"]
PRIVACY_NOTICE = (
    "Privacy Notice: Reporter contact information is hidden from public browse "
    "listings and shown only inside item details or match results to help reunite "
    "belongings with their owners."
)
