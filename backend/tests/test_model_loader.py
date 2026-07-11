from app.services.model_loader import ai_probability_from_result, clean_text


def test_ai_probability_openai_fake():
    assert ai_probability_from_result("FAKE", 0.82) == 0.82


def test_ai_probability_openai_real():
    assert ai_probability_from_result("REAL", 0.75) == 0.25


def test_ai_probability_fakespot_ai():
    assert ai_probability_from_result("AI", 0.91) == 0.91


def test_ai_probability_fakespot_human():
    assert ai_probability_from_result("Human", 0.88) == 0.12


def test_clean_text_normalizes_whitespace():
    assert clean_text("  Hello   world  ") == "Hello world"


def test_clean_text_replaces_smart_quotes():
    result = clean_text("He said \u201chello\u201d")
    assert '"' in result
    assert "\u201c" not in result
