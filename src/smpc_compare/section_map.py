"""Stage 2: which Swiss FI heading belongs to which EMA SmPC section."""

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
