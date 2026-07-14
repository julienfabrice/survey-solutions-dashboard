# Survey Solutions Dashboard

Dashboard affichant automatiquement tous les formulaires soumis sur un serveur
Survey Solutions, avec des colonnes déduites dynamiquement de la structure de
chaque questionnaire (même logique que kobo-dashboard).

Stack : **FastAPI + ssaw** (backend) / **React (Vite)** (frontend) / **MySQL sur Railway**.

## 1. Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# -> édite .env avec ton mot de passe Survey Solutions + credentials MySQL Railway
uvicorn app.main:app --reload --port 8000
```

Doc interactive : http://localhost:8000/docs

## 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

App : http://localhost:5173

Si le backend ne tourne pas sur `localhost:8000`, crée un `.env` dans `frontend/`
avec `VITE_API_URL=http://ton-url:port`.

## 3. Points à vérifier absolument avant de tester en vrai

Le code est écrit à partir de la documentation officielle du package `ssaw`
(https://ssaw.readthedocs.io) et de la structure REST classique de Survey
Solutions, mais **chaque instance peut différer légèrement**. Avant de considérer
que ça "ne marche pas", vérifie dans ton Swagger
(`https://surveysolution.fidarca.org:8443/primary/apidocs/index.html`) :

1. **`app/services/ssaw_client.py`** — `get_interview_answers()` : le chemin exact
   de l'endpoint (`/api/v2/interviews/{id}`) et la forme du JSON retourné
   (le nom du champ contenant les réponses, ex. `Answers`).
2. **`app/services/flatten.py`** — les clés `Variable` / `Answer` / `RosterVector`
   dans chaque élément de réponse : adapte-les si le Swagger montre des noms
   différents (ex. `PropertyName` au lieu de `Variable`).
3. **Authentification** — le code utilise Basic Auth (utilisateur/mot de passe).
   Si ton serveur exige un token, il faudra adapter `get_interview_answers()`.

## 4. Architecture

```
backend/
  app/
    main.py              # point d'entrée FastAPI + CORS
    config.py             # variables d'env (.env)
    database.py           # connexion MySQL (SQLAlchemy)
    services/
      ssaw_client.py      # appels à Survey Solutions (ssaw + REST direct)
      flatten.py           # aplatissement dynamique des réponses
    routers/
      surveys.py           # GET /api/surveys/  -> liste des questionnaires
      data.py               # GET /api/data/{id} -> soumissions aplaties + colonnes
frontend/
  src/
    App.jsx                # sélection questionnaire + auto-refresh (60s) + bouton manuel
    components/
      SurveySelector.jsx
      DynamicTable.jsx      # table générique, colonnes déduites du backend
    api/client.js           # appels axios vers le backend
```

## 5. Prochaines étapes possibles

- Ajouter une persistance en MySQL (historiser les soumissions au lieu de tout
  re-fetcher à chaque refresh) — les modèles SQLAlchemy sont à créer dans
  `backend/app/models/`.
- Filtres par statut d'interview (`Completed`, `ApprovedBySupervisor`, etc.).
- Export CSV/Excel du tableau affiché.
