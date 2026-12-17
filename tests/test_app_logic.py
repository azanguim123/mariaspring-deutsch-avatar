"""Tests de la logique de l'interface (sans lancer Gradio)."""
from types import SimpleNamespace

from src import app

CHAPTERS = [
    {
        "id": "a1_x", "level": "A1", "title": "Beim Arzt",
        "objectives": ["Symptome beschreiben"], "vocabulary": ["der Kopf", "das Fieber"],
        "photos": [
            {"id": "p1", "url": "/assets/chapters/a1/p1.jpg", "description": "Eine Frau",
             "prompt_questions": ["Was hat die Frau?", "Wo ist sie?"]},
            {"id": "p2", "url": "/assets/chapters/a1/missing.jpg", "description": "Ein Arzt",
             "prompt_questions": ["Wer ist das?"]},
        ],
    },
    {"id": "b1_y", "level": "B1", "title": "Wohnen", "photos": []},
]


def test_chapter_choices_by_level():
    assert app.chapter_choices(CHAPTERS, "A1") == [("Beim Arzt", "a1_x")]
    assert app.chapter_choices(CHAPTERS, "B2") == []


def test_find_chapter_and_photo():
    chapter = app.find_chapter(CHAPTERS, "a1_x")
    assert chapter["title"] == "Beim Arzt"
    assert app.find_chapter(CHAPTERS, "nope") is None
    assert app.find_photo(chapter, "p2")["description"] == "Ein Arzt"
    assert app.find_photo(None, "p2") is None


def test_photo_choices_use_first_question():
    labels = app.photo_choices(app.find_chapter(CHAPTERS, "a1_x"))
    assert labels == [("Foto 1: Was hat die Frau?", "p1"), ("Foto 2: Wer ist das?", "p2")]
    assert app.photo_choices(None) == []


def test_photo_file_only_when_image_exists(tmp_path):
    (tmp_path / "assets/chapters/a1").mkdir(parents=True)
    (tmp_path / "assets/chapters/a1/p1.jpg").write_bytes(b"jpg")
    chapter = app.find_chapter(CHAPTERS, "a1_x")
    assert app.photo_file(app.find_photo(chapter, "p1"), tmp_path).endswith("p1.jpg")
    assert app.photo_file(app.find_photo(chapter, "p2"), tmp_path) is None
    assert app.photo_file(None, tmp_path) is None


def test_info_texts():
    chapter = app.find_chapter(CHAPTERS, "a1_x")
    assert "der Kopf, das Fieber" in app.chapter_info(chapter)
    assert "Wo ist sie?" in app.photo_info(chapter["photos"][0])
    assert "Kein Foto" in app.photo_info(None)
    assert "Kein Kapitel" in app.chapter_info(None)


def test_chat_history_hides_system_prompt():
    session = SimpleNamespace(messages=[
        {"role": "system", "content": "secret"},
        {"role": "assistant", "content": "Hallo!"},
        {"role": "user", "content": "Hi"},
    ])
    assert app.chat_history(session) == session.messages[1:]
    assert app.chat_history(None) == []


def test_real_chapters_have_a1():
    chapters = app.load_all_chapters()
    assert app.chapter_choices(chapters, "A1")


def test_every_level_has_a_chapter_with_photos():
    chapters = app.load_all_chapters()
    for level in app.LEVELS:
        choices = app.chapter_choices(chapters, level)
        assert choices, f"no chapter for {level}"
        assert app.photo_choices(app.find_chapter(chapters, choices[0][1]))
    ids = [c["id"] for c in chapters]
    assert len(ids) == len(set(ids))
