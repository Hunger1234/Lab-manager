from pathlib import Path
from openpyxl import load_workbook

# -------------------------------
# CONFIG – column names
# -------------------------------

CHEMICAL_NAME_EN_COL = "Chemical_EN"
CHEMICAL_NAME_CZ_COL = "Chemical_CZ"
LOCATION_COL = "Location"
CAS_COL = "CAS No."

# -------------------------------
# Helpers
# -------------------------------

def normalize(text: str) -> str:
    """Normalize text for comparison"""
    return str(text).strip().lower()


def load_chemical_workbook(xls_path: str):
    path = Path(__file__).parent / xls_path               # upravit cestu podle adresáře s tímto souborem
    if not path.exists():
        raise FileNotFoundError(f"Chemical database not found:\n{path}")
    return load_workbook(path, data_only=True)


# -------------------------------
# Main search function
# -------------------------------

def search_chemical(
    *,
    query: str,
    xls_path: str,
) -> dict:
    """
    Search chemical across all sheets by EN name, CZ name, or CAS.

    Returns:
    {
        "found": bool,
        "matches": [
            {
                "sheet": "Solvents",
                "chemical_en": "Acetone",
                "chemical_cz": "Aceton",                
                "location": "Cabinet F1",
                "cas": "67-64-1"
            }
        ]
    }
    """

    wb = load_chemical_workbook(xls_path)
    query_norm = normalize(query)

    matches = []

    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]

        # --- Read header row ---
        headers = {}
        for idx, cell in enumerate(ws[1], start=1):
            headers[cell.value] = idx

        required = {
            CHEMICAL_NAME_EN_COL,
            CHEMICAL_NAME_CZ_COL,            
            LOCATION_COL,
            CAS_COL,
        }

        if not required.issubset(headers):
            continue  # skip sheet if structure is wrong

        # --- Iterate rows ---
        for row in ws.iter_rows(min_row=2, values_only=True):
            en = row[headers[CHEMICAL_NAME_EN_COL] - 1]
            cz = row[headers[CHEMICAL_NAME_CZ_COL] - 1]            
            location = row[headers[LOCATION_COL] - 1]
            cas = row[headers[CAS_COL] - 1]

            if not any([en, cz, cas]):
                continue

            if (
                (en and query_norm in normalize(en))
                or (cz and query_norm in normalize(cz))
                or (cas and query_norm in normalize(cas))
            ):
                matches.append({
                    "sheet": sheet_name,
                    "chemical_en": en,
                    "chemical_cz": cz,                    
                    "location": location,
                    "cas": cas,
                })

    return {
        "found": len(matches) > 0,
        "matches": matches
    }