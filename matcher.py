"""Explainable AI matching engine for FindIt AI."""

from datetime import datetime
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from config import (
    COLOR_GROUPS,
    CONFIDENCE_THRESHOLDS,
    DATE_SIMILARITY_RULES,
    MATCH_WEIGHTS,
    PARTIAL_COLOR_MATCH_SCORE,
    PARTIAL_LOCATION_MATCH_SCORE,
    POSSIBLE_MATCH_MIN_SCORE,
)

# Common filler words ignored when checking location keyword overlap
_LOCATION_STOPWORDS = {"the", "a", "an", "near", "at", "in", "on", "of", "and", "other"}


def _normalize(text: str) -> str:
    """Return lowercase stripped text for safe comparisons."""
    return str(text or "").strip().lower()


def score_category(cat_a: str, cat_b: str) -> tuple[float, str | None]:
    """Compare item categories using an exact match rule."""
    if _normalize(cat_a) == _normalize(cat_b) and _normalize(cat_a):
        return 1.0, f"Same item category ({cat_a})."
    return 0.0, None


def score_color(color_a: str, color_b: str) -> tuple[float, str | None]:
    """Compare item colors with exact match and color-family similarity rules."""
    norm_a = _normalize(color_a)
    norm_b = _normalize(color_b)

    if not norm_a or not norm_b:
        return 0.0, None

    if norm_a == norm_b:
        return 1.0, f"Same color ({color_a})."

    # Partial credit if one color name contains the other (e.g., Blue vs Navy Blue)
    if norm_a in norm_b or norm_b in norm_a:
        return PARTIAL_COLOR_MATCH_SCORE, f"Similar color ({color_a} and {color_b})."

    # Partial credit if both colors belong to the same color family
    for group_colors in COLOR_GROUPS.values():
        if norm_a in group_colors and norm_b in group_colors:
            return PARTIAL_COLOR_MATCH_SCORE, f"Similar color family ({color_a} and {color_b})."

    return 0.0, None


def score_location(loc_a: str, loc_b: str) -> tuple[float, str | None]:
    """Compare campus locations using exact match and keyword overlap rules."""
    norm_a = _normalize(loc_a)
    norm_b = _normalize(loc_b)

    if not norm_a or not norm_b:
        return 0.0, None

    if norm_a == norm_b:
        return 1.0, f"Both reported near {loc_a}."

    words_a = {w for w in norm_a.replace("/", " ").split() if w not in _LOCATION_STOPWORDS}
    words_b = {w for w in norm_b.replace("/", " ").split() if w not in _LOCATION_STOPWORDS}
    shared_words = words_a & words_b

    if shared_words:
        return (
            PARTIAL_LOCATION_MATCH_SCORE,
            f"Reported in related areas ({loc_a} and {loc_b}).",
        )

    return 0.0, None


def score_date(date_a: str, date_b: str) -> tuple[float, str | None]:
    """Compare lost and found dates; closer dates receive higher scores."""
    try:
        dt_a = datetime.strptime(str(date_a).strip(), "%Y-%m-%d").date()
        dt_b = datetime.strptime(str(date_b).strip(), "%Y-%m-%d").date()
    except ValueError:
        return 0.0, None

    days_diff = abs((dt_a - dt_b).days)

    for max_days, sub_score in DATE_SIMILARITY_RULES:
        if days_diff <= max_days:
            if days_diff == 0:
                return sub_score, "Reported on the same date."
            day_label = "day" if days_diff == 1 else "days"
            return sub_score, f"Dates are close ({days_diff} {day_label} apart)."

    return 0.0, None


def compute_description_similarities(
    target_description: str,
    candidate_descriptions: list[str],
) -> list[tuple[float, list[str]]]:
    """Compute TF-IDF cosine similarity and shared keywords for descriptions."""
    if not candidate_descriptions:
        return []

    target_clean = str(target_description or "").strip()
    if not target_clean:
        return [(0.0, []) for _ in candidate_descriptions]

    corpus = [target_clean] + [str(desc or "").strip() for desc in candidate_descriptions]

    # Fit TF-IDF with English stop words; fall back if all tokens are stop words
    matrix = None
    feature_names = None
    for stop_words in ("english", None):
        try:
            vectorizer = TfidfVectorizer(stop_words=stop_words)
            matrix = vectorizer.fit_transform(corpus)
            feature_names = vectorizer.get_feature_names_out()
            break
        except ValueError:
            continue

    if matrix is None or feature_names is None:
        return [(0.0, []) for _ in candidate_descriptions]

    similarities = cosine_similarity(matrix[0:1], matrix[1:])[0]
    target_nonzero = set(matrix[0].nonzero()[1])

    results: list[tuple[float, list[str]]] = []
    for idx, sim_value in enumerate(similarities):
        cand_nonzero = set(matrix[idx + 1].nonzero()[1])
        shared_indices = target_nonzero & cand_nonzero
        shared_keywords = sorted(str(feature_names[i]) for i in shared_indices)[:4]
        clamped_sim = max(0.0, min(1.0, float(sim_value)))
        results.append((clamped_sim, shared_keywords))

    return results


def classify_match(score: int) -> str:
    """Classify a heuristic match score into High, Medium, or Low Match."""
    if score >= CONFIDENCE_THRESHOLDS["high"]:
        return "High Match"
    if score >= CONFIDENCE_THRESHOLDS["medium"]:
        return "Medium Match"
    return "Low Match"


def find_matches(
    target_item: dict,
    candidate_items: list[dict],
    min_score: int = 0,
) -> list[dict]:
    """Compare a target item against opposite-type candidates and rank matches."""
    target_type = target_item.get("report_type")
    target_id = target_item.get("id")

    # Only compare lost items against found items and vice versa
    eligible_candidates = [
        item
        for item in candidate_items
        if item.get("report_type") != target_type
        and (target_id is None or item.get("id") != target_id)
    ]

    if not eligible_candidates:
        return []

    desc_results = compute_description_similarities(
        target_item.get("description", ""),
        [item.get("description", "") for item in eligible_candidates],
    )

    matches: list[dict] = []
    for candidate, (desc_sim, shared_keywords) in zip(eligible_candidates, desc_results):
        cat_score, cat_reason = score_category(
            target_item.get("category", ""), candidate.get("category", "")
        )
        color_score, color_reason = score_color(
            target_item.get("color", ""), candidate.get("color", "")
        )
        loc_score, loc_reason = score_location(
            target_item.get("location", ""), candidate.get("location", "")
        )
        date_score, date_reason = score_date(
            target_item.get("item_date", ""), candidate.get("item_date", "")
        )

        # Calculate weighted contribution for each factor (total out of 100)
        cat_points = cat_score * MATCH_WEIGHTS["category"]
        color_points = color_score * MATCH_WEIGHTS["color"]
        loc_points = loc_score * MATCH_WEIGHTS["location"]
        date_points = date_score * MATCH_WEIGHTS["date"]
        desc_points = desc_sim * MATCH_WEIGHTS["description"]

        total_score = int(round(cat_points + color_points + loc_points + date_points + desc_points))
        total_score = max(0, min(100, total_score))

        if total_score < min_score:
            continue

        reasons: list[str] = []
        for reason in (cat_reason, color_reason, loc_reason, date_reason):
            if reason:
                reasons.append(reason)

        if desc_sim >= 0.15:
            if shared_keywords:
                kw_text = ", ".join(shared_keywords)
                reasons.append(f"Descriptions have similar keywords ({kw_text}).")
            else:
                reasons.append("Descriptions are textually similar.")

        if not reasons:
            reasons.append("Limited overlap across category, color, location, date, and description.")

        matches.append(
            {
                "item": candidate,
                "score": total_score,
                "confidence": classify_match(total_score),
                "reasons": reasons,
                "breakdown": {
                    "category": round(cat_points, 1),
                    "color": round(color_points, 1),
                    "location": round(loc_points, 1),
                    "date": round(date_points, 1),
                    "description": round(desc_points, 1),
                },
                "description_similarity": round(desc_sim, 3),
            }
        )

    # Rank best matches first
    matches.sort(
        key=lambda m: (m["score"], m["description_similarity"], m["item"].get("id", 0)),
        reverse=True,
    )
    return matches


def count_possible_match_pairs(
    lost_items: list[dict],
    found_items: list[dict],
    min_score: int = POSSIBLE_MATCH_MIN_SCORE,
) -> int:
    """Count how many (lost, found) item pairs meet the possible match threshold."""
    if not lost_items or not found_items:
        return 0

    possible_pairs = 0
    for lost_item in lost_items:
        matches = find_matches(lost_item, found_items, min_score=min_score)
        possible_pairs += len(matches)
    return possible_pairs
