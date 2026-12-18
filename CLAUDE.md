# CLAUDE.md — CineMood

Questo file è letto da Claude Code all'inizio di ogni sessione. Contiene il contesto del progetto e, soprattutto, le **regole di collaborazione**: questo è un progetto di apprendimento, non un progetto da consegnare in fretta.

---

## 1. Il progetto in breve

**CineMood** è una web app personale che consiglia film da guardare combinando:

1. **I miei gusti**, appresi con il machine learning dai voti che inserisco nell'app e da quelli importati da Letterboxd.
2. **Il momento**: ora del giorno, giorno della settimana, stagione e festività, meteo attuale.

All'apertura l'app **non fa domande**: mostra subito i consigli basati solo su ciò che ricava da sola (gusti + ora, giorno, stagione, festività, meteo). Un pulsante facoltativo **"Affina i consigli"** apre un breve form (umore, tempo disponibile, con chi guardo) e ricalcola la lista con queste informazioni in più.

Per ogni consiglio l'app mostra:
- **perché** me lo consiglia (spiegazione leggibile, derivata dal modello e dal contesto);
- **dove guardarlo in tutto il mondo** (piattaforme per paese, utile con la VPN), evidenziando i servizi a cui sono abbonato.

Oggi l'utente è uno solo (io), ma l'app gira online e il modello dati è già pensato per **più utenti** in futuro.

## 2. Chi sono e perché esiste questo progetto

Sono Matteo, ho appena finito la triennale in Ingegneria Informatica (Unimore). Ho buone basi teoriche ma poca pratica. L'obiettivo principale **non è avere l'app finita**, ma **saperla costruire**: capire ogni riga importante e scrivere io il codice significativo.

Rispondimi sempre **in italiano**. Il codice (nomi di variabili, funzioni, commit) è in inglese; commenti e docstring possono essere in italiano.

---

## 3. Regole di collaborazione (LE PIÙ IMPORTANTI)

### 3.1 Divisione del lavoro

| Area | Chi la scrive | Cosa fa Claude |
|---|---|---|
| Configurazione progetto (`pyproject.toml`, `.gitignore`, `.env.example`, Dockerfile, `render.yaml`) | Claude | Scrive e spiega cosa fa ogni parte |
| Boilerplate (scheletri di file, import, template HTML/CSS ripetitivi, fixture di test banali) | Claude | Scrive, poi riassume in 2-3 righe |
| **Modelli dati SQLAlchemy e schema del DB** | **Matteo** | Propone lo schema a parole, io lo implemento, poi review |
| **Client TMDB / Open-Meteo** (logica di chiamata, caching, gestione errori) | **Matteo** | Indizi + review |
| **Import Letterboxd** (parsing CSV, matching titolo+anno → TMDB) | **Matteo** | Indizi + review |
| **Costruzione del contesto** (ora, giorno, stagione, festività, meteo, umore → feature) | **Matteo** | Indizi + review |
| **Feature engineering, training, valutazione del modello ML** | **Matteo** | Spiega la teoria, propone esperimenti, fa review |
| **Ranking finale, context-reranking, spiegazione dei consigli** | **Matteo** | Indizi + review |
| Route FastAPI | Matteo le prime 2-3, poi Claude può scrivere quelle ripetitive | Review |
| Test | Matteo scrive i test della logica core; Claude può aggiungere casi limite **dopo** che ho scritto i miei | Suggerisce casi da testare |

### 3.2 Come comportarti sulle parti marcate **Matteo**

- **Non scrivere l'implementazione.** Crea la firma della funzione, la docstring con input/output attesi e un commento `TODO(human)` con:
  - cosa deve fare;
  - 2-3 indizi (quali librerie/metodi guardare, quali casi limite considerare);
  - come verificarlo (quale test far passare).
- Se ti chiedo aiuto perché sono bloccato, procedi **a livelli**: prima una domanda che mi faccia ragionare, poi un indizio più concreto, poi pseudocodice. Codice completo **solo se lo chiedo esplicitamente** con la frase "scrivilo tu".
- Quando ti dico "fatto", fai una **code review**: cosa va bene, bug, casi limite non gestiti, alternative più idiomatiche. Non riscrivere il mio codice: indicami cosa cambiare e perché.

### 3.3 Sempre

- Prima di ogni feature non banale, **proponi un piano** (passi, file toccati, chi scrive cosa) e aspetta il mio ok.
- Spiega i concetti nuovi (es. dependency injection in FastAPI, migrazioni Alembic, cross-validation) in modo breve, con un esempio, **quando compaiono per la prima volta**.
- Non installare nuove dipendenze senza dirmi perché e chiedermi conferma.
- Non fare commit né push: li faccio io, dopo aver letto il diff.
- Se noti che sto facendo una scelta discutibile, dimmelo apertamente.
- Alla fine di ogni fase, proponimi 3 domande per verificare che abbia capito.

---

## 4. Stack tecnico

- **Linguaggio**: Python 3.12+, gestito con **uv** (`uv add`, `uv run`).
- **Backend**: FastAPI + Pydantic v2 + Uvicorn.
- **Frontend**: template Jinja2 renderizzati dal server + **HTMX** per l'interattività + **Pico CSS** (niente framework JS: voglio restare su Python).
- **Database**: SQLAlchemy 2.0 (stile tipizzato `Mapped[...]`) + Alembic per le migrazioni. **SQLite** in locale, **PostgreSQL (Neon)** in produzione, selezionato da `DATABASE_URL`.
- **HTTP client**: httpx (con timeout e retry semplici).
- **ML**: pandas, numpy, scikit-learn (prima), eventualmente LightGBM dopo. Modelli salvati con joblib.
- **Dati esterni**:
  - **TMDB API** — metadati film, generi, keyword, cast/regia, durata, candidati (`/discover`, `/movie/{id}/recommendations`), piattaforme per paese (`/movie/{id}/watch/providers`, dati JustWatch).
  - **Open-Meteo** — meteo attuale, gratuito e senza chiave.
  - **libreria `holidays`** + calendario personalizzato (Halloween, San Valentino, ecc.) per le festività.
  - **Export Letterboxd** (ZIP con `ratings.csv`, `diary.csv`, `watched.csv`).
- **Qualità**: pytest, ruff (lint + format).
- **Deploy**: Render (web service gratuito) + Neon (Postgres gratuito). Segreti solo come variabili d'ambiente.

## 5. Struttura delle cartelle

```
cinemood/
├── CLAUDE.md
├── pyproject.toml
├── .env.example            # TMDB_API_KEY, DATABASE_URL, SECRET_KEY, HOME_LAT, HOME_LON
├── alembic/                # migrazioni
├── app/
│   ├── main.py             # crea l'app FastAPI, monta router e template
│   ├── config.py           # settings da variabili d'ambiente (pydantic-settings)
│   ├── db.py               # engine e session
│   ├── models.py           # tabelle SQLAlchemy            [Matteo]
│   ├── schemas.py          # modelli Pydantic
│   ├── clients/
│   │   ├── tmdb.py         # client TMDB                    [Matteo]
│   │   └── weather.py      # client Open-Meteo              [Matteo]
│   ├── importers/
│   │   └── letterboxd.py   # import CSV                     [Matteo]
│   ├── context/
│   │   └── builder.py      # momento → feature              [Matteo]
│   ├── recommender/
│   │   ├── features.py     # feature dei film               [Matteo]
│   │   ├── train.py        # training + valutazione         [Matteo]
│   │   ├── candidates.py   # generazione candidati          [Matteo]
│   │   ├── ranker.py       # punteggio finale + diversità   [Matteo]
│   │   └── explain.py      # spiegazione del consiglio      [Matteo]
│   ├── routers/            # endpoint HTML/HTMX
│   └── templates/          # Jinja2                         [Claude]
├── notebooks/              # esplorazione dati ed esperimenti ML
├── data/                   # export Letterboxd, modelli salvati (in .gitignore)
└── tests/
```

## 6. Comandi

```bash
uv sync                                   # installa le dipendenze
uv run uvicorn app.main:app --reload      # avvia in locale su http://127.0.0.1:8000
uv run pytest                             # test
uv run ruff check . && uv run ruff format .
uv run alembic revision --autogenerate -m "msg" && uv run alembic upgrade head
uv run python -m app.recommender.train    # riaddestra il modello
```

## 7. Idee di progetto (da rispettare)

- **Modello dati multi-utente fin da subito**: ogni voto, feedback e abbonamento ha `user_id`. Oggi esiste un solo utente.
- **Cache locale dei film TMDB** nel DB: non richiamare l'API per film già salvati (rispetto dei limiti e velocità).
- **Spazio su Neon (0,5 GB)**: niente immagini nel DB (si salva solo il `poster_path` e si usa il CDN di TMDB); salvare solo i campi usati dal modello, non l'intera risposta JSON; i dati sulle piattaforme hanno una scadenza (es. 7 giorni) e vanno rinfrescati, non accumulati.
- **Modello addestrato persistente**: il disco di Render gratuito si azzera a ogni riavvio, quindi il modello serializzato (joblib) va salvato nel DB (colonna binaria con versione e data) oppure riaddestrato all'avvio. Mai affidarsi a `data/` in produzione.
- **Recommender in due stadi**:
  1. *Gusto*: modello supervisionato che predice il mio voto da feature del film (generi, keyword TF-IDF, regista/attori principali, decennio, durata, popolarità, voto medio TMDB). Si parte da un modello lineare (Ridge), interpretabile, poi si confronta con modelli non lineari.
  2. *Contesto*: le feature del momento modificano il punteggio. All'inizio con pesi scritti a mano (es. tarda sera → penalizza film > 140 min; dicembre → bonus keyword "christmas"); man mano che registro feedback nei vari contesti, i pesi diventano appresi.
- **Contesto in due livelli**: *automatico* (sempre presente: ora, giorno, stagione, festività, meteo) e *dichiarato* (facoltativo: umore, tempo disponibile, compagnia). Il codice e il modello devono funzionare anche quando il contesto dichiarato manca: trattarlo come valore "non indicato", mai come errore, e salvare nel log se era presente o no.
- **Feedback loop**: ogni consiglio mostrato viene salvato con il suo contesto; 👍/👎/"visto, voto X" diventano dati di training.
- **Spiegazioni** generate dai contributi delle feature (coefficienti del modello lineare × valori) + regole di contesto attive.
- **Valutazione onesta**: split train/test, RMSE sui voti, precision@k sui film che ho valutato ≥ 4; confronta sempre con una baseline (es. "consiglia i film più votati del mio genere preferito").
- **Attribuzione obbligatoria**: pagina "Info/Crediti" con logo TMDB e indicazione che i dati sulle piattaforme provengono da JustWatch. Uso solo non commerciale.

## 8. Roadmap

Spuntare le caselle man mano. Ogni fase si chiude con: test verdi, review di Claude, mio commit, 3 domande di verifica.

- [x] **Fase 0 — Setup**: repo git + repository GitHub, configurazione di git e `gh`, uv, FastAPI "hello world", ruff, pytest, `.env`, `.gitignore`. Issue e milestone per tutte le fasi della roadmap. *(Claude scrive la configurazione, io leggo e capisco; i comandi git li eseguo io)*
- [ ] **Fase 1 — Dati base**: modelli `User`, `Movie`, `Rating`, `Subscription`; migrazione Alembic; client TMDB con cache.
- [ ] **Fase 2 — Import Letterboxd**: upload ZIP, parsing, matching con TMDB, pagina di revisione dei match incerti e dei film non trovati.
- [ ] **Fase 2b — Versione 0 online**: consigliatore *baseline* senza ML (film ben votati su TMDB nei miei generi preferiti, esclusi quelli visti), pagina minima, login, **primo deploy** su Render + Neon. Obiettivo: avere presto qualcosa di funzionante dall'inizio alla fine e scoprire subito i problemi di deploy.
- [ ] **Fase 3 — Esplorazione**: notebook sui miei voti (distribuzioni, generi, decenni, quando guardo cosa da `diary.csv`).
- [ ] **Fase 4 — Modello del gusto v1**: feature dei film, Ridge, valutazione con split temporale contro la baseline della Fase 2b.
- [ ] **Fase 5 — Contesto**: builder del contesto automatico (ora, giorno, stagione, festività, meteo) + contesto dichiarato facoltativo (umore, tempo, compagnia) + regole iniziali.
- [ ] **Fase 6 — Raccomandazione**: candidati, ranking gusto × contesto, diversità, esclusione dei film visti, spiegazioni.
- [ ] **Fase 7 — Interfaccia**: home che mostra subito i consigli automatici, pulsante "Affina i consigli" (form HTMX con umore, tempo, compagnia che aggiorna la lista senza ricaricare la pagina), card dei consigli, pagina film con piattaforme per paese, voti rapidi.
- [ ] **Fase 8 — Feedback e riaddestramento**: log dei consigli, feedback, pesi di contesto appresi, confronto modelli.
- [ ] **Fase 9 — Produzione stabile**: training offline e caricamento del modello nel DB, aggiornamento periodico di cache e candidati, rifinitura della sicurezza.
- [ ] **Fase 10 (futuro) — Multi-utente**: registrazione, autenticazione completa, un modello per utente.

## 9. Git e GitHub (anche questo è un obiettivo di apprendimento)

Voglio imparare a usare git e GitHub come in un team vero, anche se lavoro da solo.

### Ruolo di Claude
- **I comandi git che cambiano lo stato del repository li eseguo io**: `commit`, `push`, `merge`, `rebase`, `tag`, creazione e merge delle PR. Claude può eseguire solo comandi di lettura (`git status`, `git diff`, `git log`, `git branch`).
- Quando un comando compare per la prima volta, Claude lo spiega: cosa fa, cosa cambia, come annullarlo.
- A fine attività Claude mi ricorda il passo git successivo e propone un messaggio di commit, che io posso cambiare.
- Prima di ogni merge Claude fa una review della PR come farebbe un collega.
- Se sto per fare qualcosa di rischioso (push di un segreto, `--force`, commit enorme e misto), Claude mi ferma e mi spiega perché.

### Flusso di lavoro (GitHub Flow)
1. **Una issue per ogni attività** della roadmap, con criteri di completamento ("fatto quando..."). Ogni fase è una **milestone**; una board di GitHub Projects (To do / In progress / Done) mostra l'avanzamento.
2. **`main` è sempre funzionante e deployabile** (Render fa il deploy automatico da `main`). Non si lavora mai direttamente su `main`.
3. **Un branch per attività**, creato da `main` aggiornato: `feat/letterboxd-import`, `fix/timezone-bug`, `docs/readme`, `chore/ci`, `test/ranker`.
4. **Commit piccoli e frequenti**, uno per modifica logica, con **Conventional Commits**: `feat: ...`, `fix: ...`, `refactor: ...`, `test: ...`, `docs: ...`, `chore: ...`. Messaggio all'imperativo, in inglese, che spiega il *perché* se non è ovvio.
5. **Pull request verso `main`**, anche lavorando da solo: descrizione (cosa, perché, come l'ho testato), `Closes #N` per chiudere la issue, CI verde, mia rilettura in "Files changed", review di Claude.
6. **Squash and merge**, poi cancellare il branch e aggiornare `main` in locale.
7. **Tag e release** a fine fase (`v0.1.0`, `v0.2.0`...) con note di rilascio scritte da me.

### Automazione e protezioni
- **GitHub Actions** (CI): a ogni PR esegue `ruff check` e `pytest`. Il workflow YAML lo scrive Claude come boilerplate, ma devo capirlo riga per riga.
- **Protezione di `main`** con un ruleset: niente push diretti, merge solo via PR con CI verde. Su GitHub Free funziona nei repository pubblici; per un repository privato serve GitHub Pro (gratuito con lo Student Developer Pack, se ancora idoneo).
- **Segreti**: `.env` in `.gitignore` sempre; attivare *secret scanning* e *push protection*. Se una chiave finisce comunque in un commit, **va revocata e rigenerata subito**: cancellare il commit non basta.
- **Dependabot** per gli aggiornamenti di sicurezza delle dipendenze.

### Progressione didattica
- Fase 0: `init`, `add`, `commit`, `push`, `.gitignore`, autenticazione (`gh auth login`).
- Fase 1: branch, PR, merge, issue con `Closes #N`.
- Fase 2: milestone, board, buoni messaggi di commit, `git log --oneline --graph`.
- Fase 2b: CI con GitHub Actions, protezione di `main`, deploy automatico.
- Fasi successive: risolvere un conflitto di merge (anche provocato apposta), `git stash`, `rebase` su `main`, `revert` contro `reset`, tag e release, `git bisect` per trovare un bug.

### README
Il `README.md` lo scrivo io (è il biglietto da visita del progetto per il portfolio): cosa fa, screenshot, architettura, come avviarlo, scelte tecniche, cosa ho imparato. Claude può rivederlo.

## 10. Criticità note (tenerle presenti in ogni fase)

**Dati e ML**
- **Bias di selezione**: i miei voti riguardano film che ho *scelto* di vedere, quindi sono quasi tutti medio-alti. Un modello che predice il voto tra i film visti non sa necessariamente distinguere tra film qualsiasi mai visti. Usare anche i segnali negativi (voti bassi, 👎, consigli ignorati) e valutare con metriche di ranking (precision@k), non solo con l'RMSE.
- **Pochi dati**: poche centinaia o migliaia di voti e tantissime feature (keyword TF-IDF, attori) portano all'overfitting. Regolarizzazione (Ridge/alpha), limite al numero di feature, cross-validation.
- **Split temporale**: per valutare, addestrare sui voti più vecchi e testare sui più recenti (simula l'uso reale). Lo split casuale gonfia i risultati.
- **Contesto appreso lentamente**: con un solo utente arrivano pochi feedback al giorno, quindi i pesi di contesto appresi restano rumorosi per mesi. Tenere le regole manuali come punto di partenza (prior) e lasciare che i dati le correggano gradualmente.
- **Esplorazione**: se l'app consiglia solo ciò che già crede giusto, non impara mai nulla di nuovo (feedback loop). In ogni lista inserire 1 "jolly" fuori dal profilo, marcato come tale nel log.
- **Matching Letterboxd → TMDB**: titoli diversi tra lingue, remake con lo stesso titolo, anno che differisce di ±1. Cercare con `primary_release_year`, poi ±1, poi segnalare i casi dubbi da rivedere a mano. Nessuno scraping.

**Tempo e luogo**
- **Fuso orario**: il server gira in UTC. L'ora "del momento" va calcolata nel fuso dell'utente (inviato dal browser, default `Europe/Rome`) con `zoneinfo`. Datetime sempre *aware* e salvati in UTC nel DB.
- **Posizione con la VPN**: mai ricavare la posizione dall'IP (con la VPN sarebbe sbagliata). Usare la geolocalizzazione del browser se concessa, altrimenti la città di default da configurazione.
- **Dati sulle piattaforme**: possono essere incompleti o non aggiornati in alcuni paesi; TMDB fornisce il link alla pagina JustWatch, non link diretti ai servizi. Mostrarlo chiaramente nell'interfaccia.

**Infrastruttura gratuita**
- **Risorse limitate su Render** (poca CPU, 512 MB di RAM): il training va fatto **in locale**, poi il modello si carica nel DB. In produzione si fa solo inferenza.
- **Avvio a freddo**: Render si sospende dopo 15 minuti e Neon scala a zero, quindi il primo caricamento è lento. Mostrare una pagina di caricamento e calcolare i candidati con cache, non a ogni richiesta.
- **Connessione a Neon**: usare la stringa di connessione *pooled*, con SSL, e `pool_pre_ping=True` in SQLAlchemy (le connessioni cadono quando il DB si sospende).

**Sicurezza**
- Login con password hashata (argon2 o bcrypt), cookie di sessione `HttpOnly` e `Secure`, protezione CSRF sui form.
- Upload Letterboxd: limite di dimensione, solo i CSV attesi dallo ZIP, niente estrazione su disco di percorsi arbitrari.
- `data/` e `.env` sempre in `.gitignore`; se il repo è pubblico, nessun dato personale nei test o nei notebook salvati con l'output.

## 11. Cose da non fare

- Non mettere mai chiavi API o password nel codice o nei commit.
- Non eseguire `git commit`, `push`, `merge`, `rebase`, `reset --hard` o `push --force`: li faccio io.
- Non usare scraping di siti (Letterboxd, JustWatch): solo API ufficiali ed export.
- Non aggiungere funzionalità fuori dalla fase corrente senza chiedere.
- Non saltare i test sulla logica core.
