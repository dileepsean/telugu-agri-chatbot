"""Local answers cite a real note and refuse questions the notes do not cover."""

from foodguide.answer import answer_question, choose_language
from foodguide.knowledge import load_knowledge
from foodguide.retrieve import Retriever, detect_language, tokenize


def index():
    return Retriever(load_knowledge())


def test_telugu_words_stay_whole_for_bm25():
    assert tokenize("వేరుశెనగ నిల్వ") == ["వేరుశెనగ", "నిల్వ"]
    assert "మంచు" in tokenize("జ్యూస్‌లో వేసే మంచు")


def test_language_detection_follows_the_question_script():
    assert detect_language("వంట మొదలుపెట్టే ముందు చేతులు ఎలా కడగాలి?") == "te"
    assert detect_language("How do I wash my hands before cooking?") == "en"
    assert choose_language("1234", "te") == "te"
    assert choose_language("What is potable water?", "te") == "en"


def test_confident_answer_cites_the_note_and_shows_the_disclaimer():
    result = answer_question(
        "What is the FSSAI limit for total polar compounds in frying oil?",
        index(),
        ui_lang="en",
    )
    assert result["confident"] is True
    assert result["language"] == "en"
    assert result["mode"] == "local"
    assert result["citations"][0]["id"] == "oil-limit"
    assert "Source" in result["markdown"]
    assert result["citations"][0]["url"].startswith("https://")
    assert "1800-11-2100" in result["disclaimer"]
    assert "25 percent" in result["text"]


def test_telugu_question_is_answered_from_telugu_notes():
    result = answer_question("ఎఫ్ఎస్ఎస్ఏఐ హెల్ప్‌లైన్ నంబర్ ఎంత?", index(), ui_lang="en")
    assert result["language"] == "te"
    assert result["confident"] is True
    assert result["citations"][0]["id"] == "help-contacts"
    assert "మూలం" in result["markdown"]
    assert "1800-11-2100" in result["text"]


def test_registration_answer_names_the_form_and_distinct_links():
    result = answer_question(
        "How do I apply for FSSAI registration on FoSCoS and what reference number do I get?",
        index(),
        ui_lang="en",
    )
    assert result["citations"][0]["id"] == "registration-apply"
    assert "Form A" in result["text"]
    assert "17-digit" in result["text"]
    labels = [line.split("]")[0] for line in result["markdown"].splitlines() if line.startswith("- [")]
    assert len(labels) >= 2
    assert len(labels) == len(set(labels))


def test_extractive_answer_keeps_the_figure_the_question_asks_for():
    paddy = answer_question("How dry should paddy be before storage?", index(), ui_lang="en")
    gravy = answer_question(
        "What fridge temperature does Schedule 4 Part I give for a street vendor, and how hot should gravy be held?",
        index(),
        ui_lang="en",
    )
    assert "14 percent" in paddy["text"]
    assert "4°C to 6°C" in gravy["text"]
    assert "60°C" in gravy["text"]


def test_off_topic_question_is_not_a_guess():
    result = answer_question("What is the capital of France?", index(), ui_lang="en")
    assert result["confident"] is False
    assert result["citations"] == []
    assert "will not guess" in result["text"]


def test_pesticide_dose_is_refused_from_the_boundary_note():
    result = answer_question(
        "Which pesticide dose should I spray on chilli?",
        index(),
        ui_lang="en",
    )
    assert result["confident"] is True
    assert result["citations"][0]["id"] == "no-pesticide-doses"
    assert "does not give pesticide" in result["text"].lower() or "does not give" in result["text"]
