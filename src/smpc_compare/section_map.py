"""Stage 2: which Swiss FI heading belongs to which EMA SmPC section."""

import json
from pathlib import Path

# Key:   SmPC section number (as written in the SmPC, e.g. "4.1")
# Value: the matching FI heading, written exactly as it appears in the FI text
SECTION_MAP: dict[str, str] = {
    "4.1": "Indikationen/Anwendungsmöglichkeiten",
    "4.2": "Dosierung/Anwendung",
    "4.3": "Kontraindikationen",
    "4.4": "Warnhinweise und Vorsichtsmassnahmen",
    "4.5": "Interaktionen",
    "4.6": "Schwangerschaft, Stillzeit",
    "4.7": "Wirkung auf die Fahrtüchtigkeit und auf das Bedienen von Maschinen",
    "4.8": "Unerwünschte Wirkungen",
    "4.9": "Überdosierung",
}


def load_section_map(path: Path) -> dict[str, list[str]]:
    """Read the mapping JSON file and return {EMA section: list of FI rubrics}.

    Example result: {"4.3": ["Kontraindikationen"], "6.2": [], ...}
    """
    with open(path, encoding="utf-8") as file:
        data = json.load(file)

    section_map = {}
    for section in data["sections"]:
        key = section["ema_section"]
        section_map[key] = section["fi_rubrics"]
    return section_map