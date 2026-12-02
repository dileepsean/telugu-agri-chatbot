"""User-facing strings that are not part of the retrieved notes."""

DISCLAIMER = {
    "en": (
        "Safety note: This is general guidance for daily hygiene and harvest handling. "
        "It is not a licence decision, a laboratory report, or medical advice. "
        "Rules and fees change. If food smells bad, looks spoiled, or sat out for a long time, "
        "do not sell it and do not eat it. Check the official page cited with the answer, "
        "or call the FSSAI helpline 1800-11-2100."
    ),
    "te": (
        "భద్రతా గమనిక: ఇది రోజువారీ పరిశుభ్రత మరియు పంట నిల్వకు సాధారణ సూచన మాత్రమే. "
        "ఇది లైసెన్స్ నిర్ణయం కాదు, ప్రయోగశాల నివేదిక కాదు, వైద్య సలహా కాదు. "
        "నియమాలు మరియు ఫీజులు మారవచ్చు. ఆహారం కంపు కొడితే, చెడిపోయినట్లు కనిపిస్తే, "
        "లేదా చాలా సేపు బయట ఉంచి ఉంటే అమ్మకండి, తినకండి. సమాధానంతో ఉన్న అధికారిక పేజీని చూడండి, "
        "లేదా ఎఫ్ఎస్ఎస్ఏఐ హెల్ప్‌లైన్ 1800-11-2100కు కాల్ చేయండి."
    ),
}

UNCERTAIN = {
    "en": (
        "I do not have a close note on that question, so I will not guess a rule or a number. "
        "Ask the Food Safety Officer in your area, or call the FSSAI helpline 1800-11-2100. "
        "For crop sprays and medicine doses, ask the nearest Krishi Vigyan Kendra and follow the label."
    ),
    "te": (
        "ఈ ప్రశ్నకు దగ్గరగా ఉన్న నోటు ఈ గైడ్‌లో లేదు. అందుకే నియమాన్ని గానీ సంఖ్యను గానీ ఊహించి చెప్పను. "
        "మీ ప్రాంత ఫుడ్ సేఫ్టీ అధికారిని అడగండి, లేదా ఎఫ్ఎస్ఎస్ఏఐ హెల్ప్‌లైన్ 1800-11-2100కు కాల్ చేయండి. "
        "పురుగు మందు మోతాదుల కోసం దగ్గరి కృషి విజ్ఞాన కేంద్రాన్ని అడిగి, సీసా మీద రాసి ఉన్నది పాటించండి."
    ),
}

LLM_FALLBACK = {
    "en": "Fluent mode did not respond, so this answer is taken straight from the local notes.",
    "te": "ఫ్లూయెంట్ మోడ్ సమాధానం ఇవ్వలేదు. కాబట్టి ఈ సమాధానం స్థానిక నోట్స్ నుంచి తీసినది.",
}

LEAD = {
    "en": "From the notes in this guide:",
    "te": "ఈ గైడ్ నోట్స్ నుంచి:",
}

SOURCE_LABEL = {"en": "Source", "te": "మూలం"}
ALSO_LABEL = {"en": "Also see", "te": "ఇవి కూడా చూడండి"}
OFFICIAL_LABEL = {"en": "Official page", "te": "అధికారిక పేజీ"}
NEAREST_LABEL = {
    "en": "Nearest note (not a confident match):",
    "te": "దగ్గరి నోటు (ఖచ్చితమైన సమాధానం కాదు):",
}
FLUENT_NOTE = {
    "en": (
        "The wording below was drafted by the optional language model from the retrieved notes only. "
        "The source cards are from this knowledge base."
    ),
    "te": (
        "కింది పదాలు, తెచ్చిన నోట్స్ ఆధారంగా మాత్రమే, ఐచ్ఛిక భాషా మోడల్ రాసినవి. "
        "మూలం కార్డులు ఈ నాలెడ్జ్ బేస్ నుంచి వచ్చినవి."
    ),
}
