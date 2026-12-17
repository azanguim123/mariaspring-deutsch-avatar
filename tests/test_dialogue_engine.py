"""Tests du moteur de dialogue : Ollama, Whisper et Edge-TTS sont simulés."""
import asyncio
import json

import pytest

from src import dialogue_engine as de

CHAPTER = {
    "id": "a1_test",
    "level": "A1",
    "title": "Test",
    "objectives": [],
    "vocabulary": [],
    "grammar_focus": [],
    "photos": [],
}


@pytest.fixture
def session(tmp_path, monkeypatch):
    replies = iter(["Hallo! Wie geht es dir?", "Sehr gut!", "Super!"])
    spoken = []
    monkeypatch.setattr(de, "generate_llm_reply", lambda messages: next(replies))
    monkeypatch.setattr(de, "synthesize_speech", lambda text, path: spoken.append((text, path)))
    s = de.OralDialogueSession(CHAPTER)
    s.audio_dir = tmp_path
    s.spoken = spoken
    return s


def test_session_starts_with_system_prompt(session):
    assert session.messages[0]["role"] == "system"
    assert "A1" in session.messages[0]["content"]


def test_start_and_reply_keep_history_and_number_audio(session, tmp_path):
    first = session.start_conversation()
    second = session.send_user_text("Mir geht es gut.")
    assert first["text"] == "Hallo! Wie geht es dir?"
    assert first["audio_path"] == str(tmp_path / "a1_test_turn_1.mp3")
    assert second["audio_path"] == str(tmp_path / "a1_test_turn_2.mp3")
    roles = [m["role"] for m in session.messages]
    assert roles == ["system", "assistant", "user", "assistant"]


def test_empty_transcript_returns_spoken_fallback(session, monkeypatch):
    monkeypatch.setattr(de, "transcribe_audio", lambda path, language="de": "")
    result = session.send_user_audio("input.wav")
    assert result["text"] == de.FALLBACK_REPLY
    assert result["audio_path"] is not None
    assert session.spoken[-1][0] == de.FALLBACK_REPLY


def test_audio_is_transcribed_then_answered(session, monkeypatch):
    monkeypatch.setattr(de, "transcribe_audio", lambda path, language="de": "Ich habe Kopfschmerzen.")
    result = session.send_user_audio("input.wav")
    assert result["transcript"] == "Ich habe Kopfschmerzen."
    assert session.messages[-2] == {"role": "user", "content": "Ich habe Kopfschmerzen."}


def test_tts_failure_does_not_break_dialogue(session, monkeypatch):
    def boom(text, path):
        raise OSError("offline")

    monkeypatch.setattr(de, "synthesize_speech", boom)
    result = session.start_conversation()
    assert result["text"] and result["audio_path"] is None


def test_generate_llm_reply_calls_ollama_chat(monkeypatch):
    captured = {}

    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {"message": {"content": "  Guten Tag!  "}}

    def fake_post(url, json, timeout):
        captured.update(url=url, payload=json)
        return FakeResponse()

    monkeypatch.setattr(de.requests, "post", fake_post)
    reply = de.generate_llm_reply([{"role": "user", "content": "Hallo"}], model="m", base_url="http://x:1/")
    assert reply == "Guten Tag!"
    assert captured["url"] == "http://x:1/api/chat"
    assert captured["payload"]["model"] == "m" and captured["payload"]["stream"] is False


def test_run_coroutine_works_inside_running_event_loop():
    async def value():
        return 42

    async def caller():
        return de._run_coroutine(value())

    assert de._run_coroutine(value()) == 42
    assert asyncio.run(caller()) == 42


def test_load_chapter(tmp_path):
    path = tmp_path / "chapters.json"
    path.write_text(json.dumps({"chapters": [CHAPTER]}), encoding="utf-8")
    assert de.load_chapter(path, "a1_test")["title"] == "Test"
    with pytest.raises(ValueError):
        de.load_chapter(path, "unknown")


def test_real_chapters_file_is_valid():
    from src.config import DATA_DIR

    chapter = de.load_chapter(DATA_DIR / "chapters.json", "a1_beim_arzt")
    for key in ("level", "title", "objectives", "vocabulary", "grammar_focus", "photos"):
        assert key in chapter
