# CineMood

Web app personale che consiglia film da guardare in base ai **miei gusti** e al **momento**: ora del giorno, giorno della settimana, stagione, festività e meteo.

## Obiettivo

CineMood combina due cose:

1. **I gusti**: un modello di machine learning impara dai voti che inserisco nell'app e da quelli importati da Letterboxd.
2. **Il contesto**: all'apertura l'app non fa domande e mostra subito i consigli, calcolati con ciò che ricava da sola. Un pulsante facoltativo "Affina i consigli" permette di indicare umore, tempo disponibile e compagnia.

Per ogni film consigliato l'app mostra:

- **perché** lo consiglia, con una spiegazione derivata dal modello e dal contesto;
- **dove guardarlo** non solo nel proprio paese ma anche negli altri riportando per ognuno i servizi in cui è presente gratuitamente o con abbonamento.

Oggi l'utente è uno solo, ma il modello dati è pensato per più utenti.

## Stato del progetto

Progetto di apprendimento in sviluppo, organizzato per fasi (vedi le [milestone](https://github.com/m4t3c/cinemood/milestones)).

- **Fase 0 (setup)**: progetto `uv`, FastAPI con endpoint `/health`, ruff, pytest e CI su GitHub Actions.
- Le funzionalità di raccomandazione non sono ancora implementate.

## Stack tecnico

| Area | Scelta | Perché |
|---|---|---|
| Linguaggio | Python 3.12, gestito con [uv](https://docs.astral.sh/uv/) | ambienti riproducibili con `uv.lock` |
| Backend | FastAPI + Pydantic v2 + Uvicorn | tipizzato, con documentazione automatica |
| Frontend | Jinja2 + HTMX + Pico CSS | interattività senza framework JavaScript |
| Database | SQLAlchemy 2.0 + Alembic; SQLite in locale, PostgreSQL (Neon) in produzione | stesso codice, database scelto da `DATABASE_URL` |
| ML | pandas, numpy, scikit-learn | si parte da un modello lineare interpretabile (Ridge) |
| Dati esterni | TMDB, Open-Meteo, libreria `holidays` | metadati dei film, piattaforme, meteo e festività |
| Qualità | pytest, ruff, GitHub Actions | controlli automatici a ogni pull request |
| Deploy | Render + Neon | piano gratuito |

## Come avviarlo in locale

Servono [uv](https://docs.astral.sh/uv/) e Git.

```bash
git clone https://github.com/m4t3c/cinemood.git
cd cinemood
uv sync                                  # installa le dipendenze (e Python 3.12 se manca)
cp .env.example .env                     # poi inserisci i tuoi valori
uv run uvicorn app.main:app --reload     # avvia il server
```

Apri <http://127.0.0.1:8000/health> per il controllo di salute e <http://127.0.0.1:8000/docs> per la documentazione automatica delle API.

Il file `.env` contiene i segreti (per esempio `TMDB_API_KEY`) e non va mai committato: è già ignorato da Git.

## Test e controlli di qualità

```bash
uv run pytest                  # test
uv run ruff check .            # lint
uv run ruff format --check .   # controllo di formattazione
```

Gli stessi controlli girano su GitHub Actions a ogni pull request verso `main`.

## Struttura del progetto

```
cinemood/
├── app/
│   ├── main.py        # crea l'app FastAPI e le route
│   └── config.py      # impostazioni da variabili d'ambiente
├── tests/             # test con pytest
├── .github/           # workflow CI e configurazione Dependabot
├── pyproject.toml     # dipendenze e configurazione di ruff e pytest
└── uv.lock            # versioni esatte delle dipendenze
```

Altre cartelle (modelli del database, client esterni, recommender, template) arriveranno con le fasi successive.

## Flusso di lavoro

Si lavora con GitHub Flow: una issue per attività, un branch per attività, commit in stile Conventional Commits e pull request verso `main` con CI verde. `main` è protetta da un ruleset e il merge avviene con *squash and merge*.

## Crediti

Questo prodotto usa l'API di TMDB ma non è approvato né certificato da TMDB. I dati sulle piattaforme di streaming provengono da JustWatch. Uso non commerciale.

## Cosa ho imparato

## Licenza

[MIT](LICENSE)
