"""Paths, reference data and constants shared by every module."""
import json
import os
from pathlib import Path

BASE = Path(__file__).parent
# PULSECHAIN_DB lets a hosted deployment keep the database on a persistent disk.
DB_PATH = Path(os.environ.get("PULSECHAIN_DB", BASE / "pulsechain.db"))
MODELS_DIR = BASE / "models"
MODEL_PATH = MODELS_DIR / "model_pipeline.joblib"
if not MODEL_PATH.exists():
    MODEL_PATH = MODELS_DIR / "lgbm_pipeline.joblib"
SHIPMENTS_PATH = BASE / "data" / "upcoming_shipments.csv"
DIST = BASE.parent / "frontend" / "dist"


def load_json(path):
    """Read a JSON file; return None if it is missing or unreadable."""
    try:
        return json.loads(path.read_text()) if path.exists() else None
    except Exception as exc:
        print("Could not read", path.name, exc)
        return None


OPTIONS = json.loads((BASE / "data" / "options.json").read_text())
STATS = json.loads((BASE / "data" / "stats.json").read_text())
METRICS = json.loads((BASE / "data" / "metrics.json").read_text())
DELAY_STATS = json.loads((BASE / "data" / "delay_stats.json").read_text())

DELAY_REASONS = [
    "Customs clearance delay",
    "Supplier stock-out or production delay",
    "Transport or freight problem",
    "Documentation or paperwork error",
    "Funding or payment delay",
    "Weather, security or access problem",
    "Other",
]

DEMO_PASSWORD = "Demo#2026"

DEMO_SITES = [
    ("Kigali Central Pharmacy", "Gasabo", "Rwanda", 3), ("Nyagatare Health Centre", "Nyagatare", "Rwanda", 2),
    ("Huye Referral Hospital", "Huye", "Rwanda", 2), ("Kampala Health Centre IV", "Kampala", "Uganda", 4),
    ("Gulu Regional Store", "Gulu", "Uganda", 3), ("Mbarara Clinic", "Mbarara", "Uganda", 2),
    ("Dodoma Regional Store", "Dodoma", "Tanzania", 3), ("Arusha Health Centre", "Arusha", "Tanzania", 2),
    ("Bujumbura Clinic", "Mukaza", "Burundi", 6), ("Gitega Hospital", "Gitega", "Burundi", 4),
    ("Juba Teaching Hospital", "Juba", "South Sudan", 5), ("Addis Ababa Depot", "Addis Ababa", "Ethiopia", 1),
    ("Nairobi County Store", "Nairobi", "Kenya", 1),
]
SLOW_COUNTRIES = {"Burundi": 1.8, "South Sudan": 1.5}

# Approximate centres of the demo districts and of each country, used to place facilities on the map.
# A facility in a district not listed here is placed at its country's centre.
DISTRICT_COORDS = {
    ("gasabo", "rwanda"): (-1.90, 30.13), ("nyagatare", "rwanda"): (-1.30, 30.33), ("huye", "rwanda"): (-2.60, 29.74),
    ("kampala", "uganda"): (0.35, 32.58), ("gulu", "uganda"): (2.77, 32.30), ("mbarara", "uganda"): (-0.61, 30.65),
    ("dodoma", "tanzania"): (-6.16, 35.75), ("arusha", "tanzania"): (-3.39, 36.68), ("mukaza", "burundi"): (-3.38, 29.36),
    ("gitega", "burundi"): (-3.43, 29.92), ("juba", "south sudan"): (4.86, 31.57), ("addis ababa", "ethiopia"): (9.03, 38.74),
    ("nairobi", "kenya"): (-1.29, 36.82),
}
COUNTRY_CENTRES = {
    "Rwanda": (-1.94, 29.87), "Uganda": (1.37, 32.29), "Tanzania": (-6.37, 34.89), "Kenya": (0.02, 37.91),
    "Burundi": (-3.37, 29.92), "South Sudan": (7.86, 29.69), "Ethiopia": (9.15, 40.49),
}
