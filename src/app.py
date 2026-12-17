"""Interface web Gradio : choix du niveau, du chapitre et de la photo, puis session orale avec l'avatar.

Lancement :
    python -m src.app
"""
import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from src.avatar_controller import AVATAR_CSS, AvatarState, render_avatar
from src.config import BASE_DIR, DATA_DIR, DEFAULT_LEVEL

LEVELS = ("A1", "A2", "B1", "B2")


# --------------------------------------------------------------------------- logique (testable)

def load_all_chapters(path: Path = DATA_DIR / "chapters.json") -> List[Dict[str, Any]]:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data["chapters"] if isinstance(data, dict) else data


def chapter_choices(chapters: List[Dict[str, Any]], level: str) -> List[Tuple[str, str]]:
    """(titre affiché, id) des chapitres d'un niveau."""
    return [(c["title"], c["id"]) for c in chapters if c["level"] == level]


def find_chapter(chapters: List[Dict[str, Any]], chapter_id: Optional[str]) -> Optional[Dict[str, Any]]:
    return next((c for c in chapters if c["id"] == chapter_id), None)


def photo_choices(chapter: Optional[Dict[str, Any]]) -> List[Tuple[str, str]]:
    if not chapter:
        return []
    return [
        (f"Foto {i}: {p.get('prompt_questions', [''])[0]}", p["id"])
        for i, p in enumerate(chapter.get("photos", []), start=1)
    ]


def find_photo(chapter: Optional[Dict[str, Any]], photo_id: Optional[str]) -> Optional[Dict[str, Any]]:
    if not chapter:
        return None
    return next((p for p in chapter.get("photos", []) if p["id"] == photo_id), None)


def photo_file(photo: Optional[Dict[str, Any]], base_dir: Path = BASE_DIR) -> Optional[str]:
    """Chemin local de l'image si elle existe (l'URL de chapters.json est relative au projet)."""
    if not photo or not photo.get("url"):
        return None
    path = base_dir / photo["url"].lstrip("/")
    return str(path) if path.is_file() else None


def photo_info(photo: Optional[Dict[str, Any]]) -> str:
    if not photo:
        return "_Kein Foto ausgewählt._"
    questions = "\n".join(f"- {q}" for q in photo.get("prompt_questions", []))
    return f"**Bildbeschreibung:** {photo.get('description', '')}\n\n**Fragen zum Bild:**\n{questions}"


def chapter_info(chapter: Optional[Dict[str, Any]]) -> str:
    if not chapter:
        return "_Kein Kapitel für dieses Niveau verfügbar._"
    vocab = ", ".join(chapter.get("vocabulary", []))
    objectives = "\n".join(f"- {o}" for o in chapter.get("objectives", []))
    return f"### {chapter['title']} ({chapter['level']})\n**Ziele:**\n{objectives}\n\n**Wortschatz:** {vocab}"


def chat_history(session) -> List[Dict[str, str]]:
    """Messages à afficher (sans le prompt système) au format `messages` de gr.Chatbot."""
    if session is None:
        return []
    return [m for m in session.messages if m["role"] in ("user", "assistant")]


# --------------------------------------------------------------------------- interface Gradio

def build_app(chapters: Optional[List[Dict[str, Any]]] = None):
    import gradio as gr

    from src.dialogue_engine import OralDialogueSession

    chapters = chapters if chapters is not None else load_all_chapters()
    levels = [lvl for lvl in LEVELS if chapter_choices(chapters, lvl)]
    start_level = DEFAULT_LEVEL if DEFAULT_LEVEL in levels else (levels[0] if levels else None)

    def initial_selection(level):
        chapter_opts = chapter_choices(chapters, level)
        chapter = find_chapter(chapters, chapter_opts[0][1]) if chapter_opts else None
        photo_opts = photo_choices(chapter)
        photo = find_photo(chapter, photo_opts[0][1]) if photo_opts else None
        return chapter_opts, chapter, photo_opts, photo

    chapter_opts0, chapter0, photo_opts0, photo0 = initial_selection(start_level)

    def avatar(state, text=""):
        return render_avatar(state, text)

    # ---- callbacks de sélection
    def on_level(level):
        chapter_opts, chapter, photo_opts, photo = initial_selection(level)
        return (
            gr.update(choices=chapter_opts, value=chapter["id"] if chapter else None),
            gr.update(choices=photo_opts, value=photo["id"] if photo else None),
            chapter_info(chapter),
            photo_file(photo),
            photo_info(photo),
        )

    def on_chapter(chapter_id):
        chapter = find_chapter(chapters, chapter_id)
        photo_opts = photo_choices(chapter)
        photo = find_photo(chapter, photo_opts[0][1]) if photo_opts else None
        return (
            gr.update(choices=photo_opts, value=photo["id"] if photo else None),
            chapter_info(chapter),
            photo_file(photo),
            photo_info(photo),
        )

    def on_photo(chapter_id, photo_id):
        photo = find_photo(find_chapter(chapters, chapter_id), photo_id)
        return photo_file(photo), photo_info(photo)

    # ---- callbacks de dialogue (générateurs : l'avatar passe par « réflexion » puis « parole »)
    def on_start(chapter_id, photo_id):
        chapter = find_chapter(chapters, chapter_id)
        if chapter is None:
            gr.Warning("Bitte wähle zuerst ein Kapitel.")
            yield None, [], None, avatar(AvatarState.IDLE)
            return
        yield gr.skip(), [], None, avatar(AvatarState.THINKING)
        session = OralDialogueSession(chapter, find_photo(chapter, photo_id))
        try:
            reply = session.start_conversation()
        except Exception as exc:
            gr.Warning(f"Sprachmodell nicht erreichbar (läuft Ollama?): {exc}")
            yield None, [], None, avatar(AvatarState.IDLE)
            return
        yield session, chat_history(session), reply["audio_path"], avatar(AvatarState.SPEAKING, reply["text"])

    def _reply(session, send):
        if session is None:
            gr.Warning("Starte zuerst das Gespräch mit « Gespräch starten ».")
            yield chat_history(session), None, avatar(AvatarState.IDLE)
            return
        yield chat_history(session), None, avatar(AvatarState.THINKING)
        try:
            result = send()
        except Exception as exc:
            gr.Warning(f"Fehler bei der Verarbeitung: {exc}")
            yield chat_history(session), None, avatar(AvatarState.IDLE)
            return
        yield chat_history(session), result.get("audio_path"), avatar(AvatarState.SPEAKING, result["text"])

    def on_text(text, session):
        text = (text or "").strip()
        if not text:
            yield chat_history(session), None, avatar(AvatarState.IDLE), ""
            return
        for history, audio, av in _reply(session, lambda: session.send_user_text(text)):
            yield history, audio, av, ""

    def on_audio(audio_path, session):
        if not audio_path:
            yield chat_history(session), None, avatar(AvatarState.IDLE), None
            return
        for history, audio, av in _reply(session, lambda: session.send_user_audio(audio_path)):
            yield history, audio, av, None

    # ---- mise en page
    with gr.Blocks(title="Mariaspring – Deutsch sprechen") as demo:
        session_state = gr.State(None)
        gr.Markdown("# Mariaspring – Deutsch sprechen mit Frau Maria")

        with gr.Row():
            with gr.Column(scale=1, min_width=280):
                level_dd = gr.Dropdown(levels, value=start_level, label="Niveau")
                chapter_dd = gr.Dropdown(
                    chapter_opts0, value=chapter0["id"] if chapter0 else None, label="Kapitel"
                )
                photo_dd = gr.Dropdown(photo_opts0, value=photo0["id"] if photo0 else None, label="Foto")
                chapter_md = gr.Markdown(chapter_info(chapter0))
                start_btn = gr.Button("Gespräch starten", variant="primary")

            with gr.Column(scale=1, min_width=280):
                avatar_html = gr.HTML(avatar(AvatarState.IDLE))
                photo_img = gr.Image(photo_file(photo0), label="Foto", interactive=False, height=240)
                photo_md = gr.Markdown(photo_info(photo0))

            with gr.Column(scale=2, min_width=360):
                chatbot = gr.Chatbot(label="Gespräch", height=420)
                reply_audio = gr.Audio(label="Antwort von Frau Maria", type="filepath", autoplay=True, interactive=False)
                mic = gr.Audio(sources=["microphone"], type="filepath", label="Sprich auf Deutsch")
                with gr.Row():
                    text_in = gr.Textbox(placeholder="… oder schreibe hier auf Deutsch", show_label=False, scale=4)
                    send_btn = gr.Button("Senden", scale=1)

        level_dd.change(on_level, level_dd, [chapter_dd, photo_dd, chapter_md, photo_img, photo_md])
        chapter_dd.input(on_chapter, chapter_dd, [photo_dd, chapter_md, photo_img, photo_md])
        photo_dd.input(on_photo, [chapter_dd, photo_dd], [photo_img, photo_md])

        start_btn.click(on_start, [chapter_dd, photo_dd], [session_state, chatbot, reply_audio, avatar_html])
        mic.start_recording(lambda: avatar(AvatarState.LISTENING), None, avatar_html)
        mic.stop_recording(on_audio, [mic, session_state], [chatbot, reply_audio, avatar_html, mic])
        send_btn.click(on_text, [text_in, session_state], [chatbot, reply_audio, avatar_html, text_in])
        text_in.submit(on_text, [text_in, session_state], [chatbot, reply_audio, avatar_html, text_in])

    return demo


def main():
    demo = build_app()
    demo.queue().launch(
        css=AVATAR_CSS,
        server_name=os.getenv("APP_HOST", "127.0.0.1"),
        server_port=int(os.getenv("APP_PORT", "7860")),
    )


if __name__ == "__main__":
    main()
