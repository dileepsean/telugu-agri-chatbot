"""Knowledge base shape: both languages, citations, and no stale threshold left unqualified."""

from urllib.parse import urlparse

from foodguide.knowledge import chunk_ids, load_knowledge

ALLOWED_HOSTS = {
    "www.fssai.gov.in",
    "fssai.gov.in",
    "foscos.fssai.gov.in",
    "icar-crri.in",
    "www.icrisat.org",
    "epubs.icar.org.in",
}


def test_languages_share_ids():
    chunks = load_knowledge()
    english = chunk_ids(chunks, "en")
    telugu = chunk_ids(chunks, "te")
    assert english == telugu
    assert len(english) >= 18


def test_every_chunk_cites_https_on_an_official_host():
    for chunk in load_knowledge():
        assert chunk.source
        assert chunk.body
        for link in chunk.links:
            parsed = urlparse(link)
            assert parsed.scheme == "https"
            assert parsed.netloc in ALLOWED_HOSTS


def test_current_turnover_is_not_left_as_12_lakh():
    chunks = { (c.lang, c.id): c for c in load_knowledge() }
    en = chunks[("en", "registration-who")].body
    te = chunks[("te", "registration-who")].body
    assert "1.5 crore" in en
    assert "not the current threshold" in en
    assert "1 ఏప్రిల్ 2026" in te
    assert "1.5 కోటి" in te
    assert "ఇప్పటి పరిమితి కాదు" in te


def test_oil_limit_states_25_percent_and_names_the_amendment():
    body = next(c.body for c in load_knowledge() if c.lang == "en" and c.id == "oil-limit")
    assert "25 percent" in body
    assert "1 July 2018" in body
    assert "shall not be used" in body
