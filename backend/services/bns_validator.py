# services/bns_validator.py

BNS_SECTIONS = {
    # --- Tumhari FIR ke sections ---
    "115(2)": {
        "title": "Voluntarily causing hurt",
        "hindi": "Jaanbujhkar chot pahunchana",
        "active": True,
        "keywords": ["hurt", "beat", "assault", "injured", "attacked", "hit", "kicked", "punched", "slapped", "chot", "maara", "peeta"]
    },
    "126(2)": {
        "title": "Wrongful restraint",
        "hindi": "Galat tarike se rokna",
        "active": True,
        "keywords": ["restrain", "stop", "block", "prevent", "held", "caught", "grabbed", "detained", "rok", "bandh"]
    },
    "351(2)": {
        "title": "Criminal intimidation",
        "hindi": "Dhamki dena",
        "active": True,
        "keywords": ["threat", "intimidate", "fear", "scare", "warn", "terrorise", "dhakka", "dara", "dhamki", "threatened"]
    },

    # --- Doosre common BNS sections ---
    "103(1)": {
        "title": "Murder",
        "hindi": "Hatya",
        "active": True,
        "keywords": ["murder", "killed", "death", "deceased", "dead body", "mara", "khoon", "hatya"]
    },
    "303(2)": {
        "title": "Theft",
        "hindi": "Chori",
        "active": True,
        "keywords": ["theft", "stolen", "steal", "missing", "chori", "le gaya", "churaya"]
    },
    "316(2)": {
        "title": "Extortion",
        "hindi": "Vasuli / Khauf dikhana",
        "active": True,
        "keywords": ["extort", "ransom", "money demand", "vasuli", "paisa maanga"]
    },
    "61(2)": {
        "title": "Criminal conspiracy",
        "hindi": "Saazish",
        "active": True,
        "keywords": ["conspiracy", "planned", "conspired", "gang", "group", "saazish", "planning"]
    },

    # --- Repealed section example ---
    "497": {
        "title": "Adultery — REPEALED",
        "hindi": "Vivahetur sambandh — HATAYA GAYA",
        "active": False,
        "keywords": []
    },
}

def validate_bns_sections(sections: list, fir_text: str) -> list:
    """
    Validates a list of BNS sections against the known lookup table and the text content of the FIR.
    Returns a list of validation results/errors.
    """
    errors = []
    text_lower = fir_text.lower() if fir_text else ""

    for section in sections:
        section = section.strip()
        if not section:
            continue

        # ---- CHECK 1: Section exist karta hai? ----
        if section not in BNS_SECTIONS:
            errors.append({
                "section": section,
                "error": "SECTION_NOT_EXISTS",
                "severity": "critical",
                "message": f"BNS section {section} exist nahi karta"
            })
            continue

        data = BNS_SECTIONS[section]

        # ---- CHECK 2: Section repealed/inactive toh nahi? ----
        if not data["active"]:
            errors.append({
                "section": section,
                "error": "SECTION_REPEALED",
                "severity": "critical",
                "message": f"Section {section} ({data['title']}) ab valid nahi — hata diya gaya hai"
            })
            continue

        # ---- CHECK 3: Section crime keywords se match karta hai? ----
        keywords = data.get("keywords", [])
        matched_words = [kw for kw in keywords if kw in text_lower]

        if not matched_words:
            errors.append({
                "section": section,
                "error": "SECTION_MISMATCH",
                "severity": "warning",
                "message": f"Section {section} ({data['title']}) — FIR text mein matching keywords nahi mile. Expected: {', '.join(keywords[:4])}"
            })
        else:
            errors.append({
                "section": section,
                "error": "VALID",
                "severity": "ok",
                "message": f"Section {section} ({data['title']}) valid — matched words: {', '.join(matched_words[:4])}"
            })

    return errors
