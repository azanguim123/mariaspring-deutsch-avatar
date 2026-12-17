from src.prompt_builder import build_system_prompt


def test_build_system_prompt_includes_level_and_title():
    chapter = {
        "id": "a1_beim_arzt",
        "level": "A1",
        "title": "Beim Arzt",
        "objectives": ["Dire où l'on a mal"],
        "vocabulary": ["der Kopf"],
        "grammar_focus": ["wehtun au datif"],
        "photos": [],
    }
    prompt = build_system_prompt(chapter, None)
    assert "A1" in prompt
    assert "Beim Arzt" in prompt

def test_prompt_forces_german_answers_and_includes_photo():
    chapter = {"id": "x", "level": "B1", "title": "Wohnen", "objectives": [], "vocabulary": ["die Miete"], "grammar_focus": []}
    photo = {"description": "Un salon", "prompt_questions": ["Was siehst du?"]}
    prompt = build_system_prompt(chapter, photo)
    assert "IMMER auf Deutsch" in prompt
    assert "die Miete" in prompt
    assert "Was siehst du?" in prompt
