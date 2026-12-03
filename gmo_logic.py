#import random
from datetime import datetime
import os
from pathlib import Path
from openpyxl import Workbook, load_workbook

# -------------------------------
# Constants
# -------------------------------

#VOLUME_ML = random.randint(1, 5)                                        #testing feature, random volume between 1 and 5 ml

EXPERIMENT_TYPES = [
    "Transformation of the bacteria for vector amplification",
    "Transformation of the bacteria for vector preparation",
    "Transfection of mammalian cells for transient expression",
    "Transfection of mammalian cells for Lentivirus production",
    "Infection of mammalian cells with lentivirus for stable cell line generation",
    "Other",
]

STORAGE_METHODS = [
    "-20°C",
    "-80°C",
    "liquid nitrogen",
    "not stored - disposed of upon completion in accordance with GMO biosafety regulations",
]

# -------------------------------
# Paths
# -------------------------------
BASE_DIR = Path(__file__).parent
LINEAGES_PATH = BASE_DIR / "lineages.txt"                               # upravit cestu podle adresáře s tímto souborem
NAMES_PATH = BASE_DIR / "names.txt"                                     # upravit cestu podle adresáře s tímto souborem
CONSTRUCTS_PATH = BASE_DIR / "constructs.txt"                           # upravit cestu podle adresáře s tímto souborem

# -------------------------------
# Helpers
# -------------------------------

def load_names(path: Path) -> list[str]:
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")
    with path.open("r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]

def load_lineages(path: Path) -> list[str]:
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")
    with path.open("r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]

def load_constructs(path: Path) -> list[str]:
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")
    with path.open("r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]

def room_for_experiment(experiment_label: str) -> str:
    if experiment_label in EXPERIMENT_TYPES[:3]:
        return "Room B2.001"
    return "Room B2.005"


def get_or_create_workbook(path: Path):
    if path.exists():
        wb = load_workbook(path)
        ws = wb.active
    else:
        wb = Workbook()
        ws = wb.active
        ws.title = "GMO Diary"
        ws.append([
            "Timestamp",
            "Name",
            "Lab room",
            "Construct",
            "Organism / Lineage",
            "Experiment description",
            "Volume (ml)",
            "Storage method",
        ])
    return wb, ws


# -------------------------------
# Main GUI-safe function
# -------------------------------

def append_gmo_entry_to_excel(
    *,
    name: str,
    construct: str,
    organism: str,
    experiment_type: str,          # ← STRING
    storage_method: str,           # ← STRING
    custom_experiment_description: str | None = None,
    excel_path: str | None = None,
    VOLUME_ML_USER_INPUT: int | None = None,
) -> str:
    """
    Append GMO experiment entry to Excel diary.
    """

    if experiment_type == "Other":
        description = custom_experiment_description or "Other"
    else:
        description = experiment_type

    lab_room = room_for_experiment(experiment_type)
    timestamp = datetime.now().strftime("%Y-%m-%d")

    if excel_path is None:
        excel_path = Path(__file__).parent / "GMO_diary.xlsx"               # upravit cestu podle adresáře s tímto souborem
    else:
        excel_path = Path(excel_path)                                       # upravit cestu podle adresáře s tímto souborem

    excel_path.parent.mkdir(parents=True, exist_ok=True)

    wb, ws = get_or_create_workbook(excel_path)

    ws.append([
        timestamp,
        name,
        lab_room,
        construct,
        organism,
        description,
        VOLUME_ML_USER_INPUT,
        storage_method,
    ])

    wb.save(excel_path)

    return str(excel_path)