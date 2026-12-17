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
│   ├── prompt_builder.py         # Construction dynamique du prompt système
│   ├── dialogue_engine.py        # Pipeline oral (STT -> LLM -> TTS)
│   ├── avatar_controller.py      # Avatar SVG animé (repos / écoute / réflexion / parole)
│   └── app.py                    # Application principale [en cours]
└── tests/
    ├── test_prompt_builder.py    # Tests du prompt système
    ├── test_dialogue_engine.py   # Tests du moteur de dialogue (LLM/STT/TTS simulés)
    └── test_avatar_controller.py # Tests des états de l'avatar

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

    [ ] Étape 4 : Interface utilisateur complète (choix du niveau, chapitre, photo active, session orale).

    [ ] Contenu : un chapitre par niveau (A1–B2) et photos thématiques dans assets/chapters/.

    [ ] Feedback : résumé de fin de session (erreurs corrigées, vocabulaire utilisé).

    [ ] Étape 5 : Tests pilotes et présentation au centre de langues Mariaspring.