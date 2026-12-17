# Mariaspring Deutsch Avatar

[![CI](https://github.com/azanguim123/mariaspring-deutsch-avatar/actions/workflows/ci.yml/badge.svg)](https://github.com/azanguim123/mariaspring-deutsch-avatar/actions/workflows/ci.yml)

Application d'entraînement à l'expression orale en allemand basée sur un avatar interactif et des supports de cours structurés par **niveau** (`A1`–`B2`), **titre de chapitre** et **photos thématiques**.

## Contexte du projet

Ce projet est né d'un besoin observé au centre de langues **Mariaspring** : les apprenants disposent de bases théoriques et de cours structurés, mais manquent d'occasions régulières et sans appréhension de pratiquer l'allemand à voix haute en dehors des heures de cours.

L'application vise à :
- Proposer des dialogues oraux alignés sur le programme et le vocabulaire de chaque chapitre.
- S'appuyer sur les photos liées au thème pour stimuler la prise de parole et la description.
- Adapter le niveau de langue, les relances et les corrections (grammaire, ordre des mots, prononciation) au niveau de l'étudiant.
- Fournir un outil complémentaire utile aux étudiants comme aux encadrants.

## Architecture du projet

```text
mariaspring-deutsch-avatar/
├── .env.example                  # Exemple de variables d'environnement
├── .gitignore                    # Règles d'exclusion Git
├── README.md                     # Documentation du projet
├── requirements.txt              # Dépendances Python
├── data/
│   └── chapters.json             # Données des chapitres, objectifs, vocabulaire et photos
├── assets/
│   └── chapters/                 # Images associées aux niveaux et thèmes
├── scripts/
│   └── run_dialogue.py           # Démo du dialogue oral dans le terminal
├── src/
│   ├── __init__.py
│   ├── config.py                 # Configuration et chemins du projet
│   ├── prompt_builder.py         # Prompt système (en allemand) construit selon chapitre et photo
│   ├── dialogue_engine.py        # Pipeline oral (STT -> LLM -> TTS)
│   ├── avatar_controller.py      # Avatar SVG animé (repos / écoute / réflexion / parole)
│   └── app.py                    # Interface web Gradio (niveau, chapitre, photo, dialogue oral)
└── tests/
    ├── test_prompt_builder.py    # Tests du prompt système
    ├── test_dialogue_engine.py   # Tests du moteur de dialogue (LLM/STT/TTS simulés)
    ├── test_avatar_controller.py # Tests des états de l'avatar
    └── test_app_logic.py         # Tests de la logique de l'interface

```

## Pipeline oral

```text
micro (.wav) ─► faster-whisper (STT, de) ─► Ollama (llama3.2) + prompt du chapitre ─► Edge-TTS (de-DE-KatjaNeural) ─► .mp3
```

## Installation

1. Cloner le dépôt :
```powershell
git clone https://github.com/azanguim123/mariaspring-deutsch-avatar.git
cd mariaspring-deutsch-avatar
```

2. Créer et activer un environnement virtuel Python :
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

3. Installer les dépendances :
```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

4. Configurer les variables d'environnement (copier puis ajuster) :
```powershell
copy .env.example .env
```

5. Installer [Ollama](https://ollama.com) et télécharger le modèle :
```powershell
ollama pull llama3.2
```

## Lancer l'interface web

```powershell
python -m src.app
```

Ouvrir http://127.0.0.1:7860 puis :
1. choisir le **niveau**, le **chapitre** et la **photo** ;
2. cliquer sur **Gespräch starten** : Frau Maria ouvre la conversation (texte + voix) ;
3. répondre **au micro** (enregistrer puis arrêter) ou **par écrit**.

L'avatar change d'état : vert = écoute, orange = réflexion, bleu avec bouche animée = parole.
Port et hôte configurables avec `APP_PORT` et `APP_HOST`.

> Qualité des corrections : avec `llama3.2` (3B), le dialogue reste fluide mais les corrections grammaticales sont parfois inexactes. Pour de meilleures corrections, utiliser un modèle plus grand, par ex. `OLLAMA_MODEL=llama3` (8B) dans `.env`.

## Lancer la démo (terminal)

```powershell
python -m scripts.run_dialogue
```

L'avatar ouvre la conversation sur le chapitre A1 « Beim Arzt ». Appuyer sur Entrée pour parler 5 secondes, `t` pour écrire, `q` pour quitter. Les réponses audio sont enregistrées dans `outputs/audio/`.

## Tests

Ollama, Whisper et Edge-TTS sont simulés : les tests tournent sans modèle ni micro.

```powershell
pytest -q
```

## Feuille de route de développement
    [x] Étape 1 : Modélisation des données par chapitre (chapters.json) et génération dynamique du prompt système (src/prompt_builder.py).

    [x] Étape 2 : Moteur de dialogue oral en allemand (STT -> LLM -> TTS).

    [x] Étape 2b : Fiabilisation du moteur : TTS compatible avec une boucle asyncio (interface web), réponse de secours vocalisée, échec TTS non bloquant, tests du moteur et CI GitHub Actions.

    [x] Étape 3 : Avatar « Frau Maria » en SVG animé en CSS : 4 états (repos, écoute, réflexion, parole), bouche synchronisée sur la durée estimée de la réponse.

    [x] Étape 4 : Interface Gradio : choix niveau → chapitre → photo, micro ou texte, réponse vocale en lecture automatique, historique, avatar réactif. Prompt système passé en allemand (llama3.2 répondait en français).

    [x] Contenu : un chapitre par niveau – A1 Beim Arzt, A2 Wohnungssuche, B1 Arbeit und Bewerbung, B2 Umwelt und Nachhaltigkeit.

    [ ] Photos thématiques (libres de droits) dans assets/chapters/ – en attendant, l'interface affiche la description et les questions de la photo.

    [ ] Feedback : résumé de fin de session (erreurs corrigées, vocabulaire utilisé).

    [ ] Étape 5 : Tests pilotes et présentation au centre de langues Mariaspring.