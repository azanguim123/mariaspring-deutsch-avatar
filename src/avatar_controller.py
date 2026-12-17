"""Avatar de la tutrice : rendu SVG animé selon l'état de la conversation.

Les animations sont en CSS pur (pas de JavaScript), ce qui fonctionne dans un composant
Gradio `gr.HTML`. Pendant la parole, la bouche s'anime pendant une durée estimée à partir
du texte, puis l'avatar revient automatiquement à l'état de repos.
"""
from enum import Enum
import html
import math

AVATAR_NAME = "Frau Maria"

# Vitesse moyenne de la voix Edge-TTS allemande (~2,5 mots/s) ; une syllabe de bouche = 0,3 s
WORDS_PER_SECOND = 2.5
MOUTH_CYCLE_SEC = 0.3
MIN_SPEAKING_SEC = 1.0
MAX_SPEAKING_SEC = 60.0


class AvatarState(str, Enum):
    IDLE = "idle"
    LISTENING = "listening"
    THINKING = "thinking"
    SPEAKING = "speaking"


STATUS_LABELS = {
    AvatarState.IDLE: "Bereit – sprich mit mir!",
    AvatarState.LISTENING: "Ich höre zu …",
    AvatarState.THINKING: "Ich denke nach …",
    AvatarState.SPEAKING: "Ich spreche …",
}


def estimate_speaking_seconds(text: str) -> float:
    """Durée approximative de la lecture à voix haute de `text`."""
    words = len(text.split())
    seconds = words / WORDS_PER_SECOND
    return round(min(max(seconds, MIN_SPEAKING_SEC), MAX_SPEAKING_SEC), 1)


def mouth_cycles(text: str) -> int:
    """Nombre d'ouvertures/fermetures de bouche pour couvrir la durée de parole."""
    return max(1, math.ceil(estimate_speaking_seconds(text) / MOUTH_CYCLE_SEC))


def render_avatar(state: AvatarState = AvatarState.IDLE, text: str = "") -> str:
    """Retourne le HTML (SVG + légende) de l'avatar dans l'état demandé."""
    state = AvatarState(state)
    mouth_style = ""
    if state is AvatarState.SPEAKING:
        mouth_style = (
            f' style="animation: mp-talk {MOUTH_CYCLE_SEC}s ease-in-out {mouth_cycles(text)};'
            f' transform-origin: 100px 142px;"'
        )
    thinking_dots = ""
    if state is AvatarState.THINKING:
        thinking_dots = (
            '<g class="mp-dots">'
            '<circle cx="150" cy="40" r="5"/><circle cx="165" cy="30" r="6"/><circle cx="182" cy="18" r="7"/>'
            "</g>"
        )
    label = html.escape(STATUS_LABELS[state])
    return f"""
<div class="mp-avatar mp-{state.value}" data-state="{state.value}">
  <svg viewBox="0 0 200 200" width="200" height="200" role="img" aria-label="{AVATAR_NAME}: {label}">
    <circle class="mp-ring" cx="100" cy="100" r="92" fill="none" stroke-width="6"/>
    <path d="M40 95 Q40 30 100 30 Q160 30 160 95 L160 150 Q130 120 100 120 Q70 120 40 150 Z" fill="#7a4a2a"/>
    <circle cx="100" cy="105" r="52" fill="#f2c9a0"/>
    <path d="M48 95 Q60 45 100 48 Q140 45 152 95 Q130 70 100 72 Q70 70 48 95 Z" fill="#7a4a2a"/>
    <g class="mp-eyes">
      <ellipse cx="80" cy="102" rx="6" ry="7" fill="#2b2b2b"/>
      <ellipse cx="120" cy="102" rx="6" ry="7" fill="#2b2b2b"/>
    </g>
    <circle cx="70" cy="122" r="7" fill="#f4a6a6" opacity=".6"/>
    <circle cx="130" cy="122" r="7" fill="#f4a6a6" opacity=".6"/>
    <ellipse class="mp-mouth" cx="100" cy="142" rx="14" ry="5" fill="#b4424a"{mouth_style}/>
    {thinking_dots}
  </svg>
  <div class="mp-status">{label}</div>
</div>
"""


AVATAR_CSS = """
.mp-avatar { display:flex; flex-direction:column; align-items:center; gap:.4rem; }
.mp-avatar svg { max-width:200px; height:auto; }
.mp-ring { stroke:#cbd5e1; }
.mp-listening .mp-ring { stroke:#22c55e; animation: mp-pulse 1.2s ease-in-out infinite; transform-origin:100px 100px; }
.mp-thinking .mp-ring { stroke:#f59e0b; }
.mp-speaking .mp-ring { stroke:#3b82f6; }
.mp-eyes { animation: mp-blink 4s infinite; transform-origin:100px 102px; }
.mp-dots circle { fill:#94a3b8; animation: mp-fade 1.2s infinite; }
.mp-dots circle:nth-child(2) { animation-delay:.2s; }
.mp-dots circle:nth-child(3) { animation-delay:.4s; }
.mp-status { font-weight:600; color:#334155; }
@keyframes mp-talk { 0%,100% { transform:scaleY(1); } 50% { transform:scaleY(2.6); } }
@keyframes mp-blink { 0%,92%,100% { transform:scaleY(1); } 95% { transform:scaleY(.1); } }
@keyframes mp-pulse { 0%,100% { opacity:1; } 50% { opacity:.35; } }
@keyframes mp-fade { 0%,100% { opacity:.2; } 50% { opacity:1; } }
"""
