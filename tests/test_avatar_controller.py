from src.avatar_controller import (
    AvatarState,
    MAX_SPEAKING_SEC,
    MIN_SPEAKING_SEC,
    estimate_speaking_seconds,
    mouth_cycles,
    render_avatar,
)


def test_speaking_time_grows_with_text_and_is_bounded():
    short = estimate_speaking_seconds("Hallo")
    long = estimate_speaking_seconds("Wie geht es dir heute? Hast du Kopfschmerzen oder Fieber?")
    assert short == MIN_SPEAKING_SEC
    assert long > short
    assert estimate_speaking_seconds("wort " * 1000) == MAX_SPEAKING_SEC


def test_mouth_cycles_cover_speaking_time():
    assert mouth_cycles("") >= 1
    assert mouth_cycles("eins zwei drei vier fünf sechs sieben acht neun zehn") == 14  # 4 s / 0.3 s


def test_render_each_state():
    for state in AvatarState:
        html = render_avatar(state)
        assert f'data-state="{state.value}"' in html
        assert "<svg" in html


def test_speaking_animates_mouth_only_when_speaking():
    speaking = render_avatar(AvatarState.SPEAKING, "Guten Morgen, wie geht es dir?")
    idle = render_avatar(AvatarState.IDLE)
    assert "mp-talk" in speaking
    assert "mp-talk" not in idle


def test_thinking_shows_dots():
    assert "mp-dots" in render_avatar(AvatarState.THINKING)
    assert "mp-dots" not in render_avatar(AvatarState.LISTENING)


def test_accepts_string_state():
    assert 'data-state="listening"' in render_avatar("listening")
