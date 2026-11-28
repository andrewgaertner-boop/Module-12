# Module 12 – User Auth & Calculation CRUD

This module finishes the backend side of the calculator project. You can register and log in, then save / browse / edit / delete calculations through a normal REST API. Everything still plugs into the same SQLAlchemy models and Pydantic schemas from earlier modules, and the CI pipeline pushes a Docker image when tests pass.

## What you get

- `POST /users/register` – create an account (`UserCreate`)
- `POST /users/login` – check the bcrypt hash, return a JWT
- Calculation BREAD under `/calculations` (auth required):
  - **B**rowse `GET /calculations`
  - **R**ead `GET /calculations/{id}`
  - **E**dit `PUT` / `PATCH /calculations/{id}`
  - **A**dd `POST /calculations`
  - **D**elete `DELETE /calculations/{id}`
- Integration tests that hit Postgres in GitHub Actions
- Docker Compose for local API + Postgres
- CI/CD that builds, tests, scans, and pushes to Docker Hub

## Project layout

```
Module-12/
├── app/
│   ├── models.py          # User + Calculation
│   ├── schemas.py         # UserCreate/Login/Read, CalculationCreate/Read/Update
│   ├── security.py        # bcrypt + JWT
│   ├── crud.py            # DB helpers
│   ├── operations.py      # add / subtract / multiply / divide
│   └── routers/
│       ├── users.py
│       └── calculations.py
├── tests/
│   ├── unit/
│   └── integration/       # users + calculations + smoke API
├── .github/workflows/ci-cd.yml
├── Dockerfile
├── docker-compose.yml
├── main.py
└── README.md
```

## Setup (local)

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## Run the API

```bash
uvicorn main:app --reload
```

- App: http://127.0.0.1:8000  
- OpenAPI / Swagger: http://127.0.0.1:8000/docs  
- ReDoc: http://127.0.0.1:8000/redoc  
- Health: http://127.0.0.1:8000/health  

### Manual check via OpenAPI

1. Open `/docs`.
2. Call **POST /users/register** with something like:

```json
{
  "username": "alice",
  "email": "alice@example.com",
  "password": "password123"
}
```

3. Call **POST /users/login** with the same username/password. Copy `access_token`.
4. Click **Authorize**, paste `Bearer <token>` (or just the token if the UI adds Bearer for you).
5. Create a calculation with **POST /calculations**:

```json
{ "operation": "add", "a": 10, "b": 5 }
```

6. Browse / read / edit / delete and confirm the responses look right.

### Same flow with curl

```bash
# register
curl -s -X POST http://127.0.0.1:8000/users/register \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","email":"alice@example.com","password":"password123"}'

# login
TOKEN=$(curl -s -X POST http://127.0.0.1:8000/users/login \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"password123"}' | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

# add a calculation
curl -s -X POST http://127.0.0.1:8000/calculations \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"operation":"multiply","a":6,"b":7}'
```

## Run integration tests

```bash
source venv/bin/activate

# everything (SQLite for DB-backed tests by default)
pytest -v

# just unit
pytest tests/unit -v -m unit

# just integration
pytest tests/integration -v -m integration
```

### Against local Postgres (closer to CI)

```bash
docker compose up -d db
export DATABASE_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/module12
pytest tests/integration -v -m integration
```

## Docker Compose (API + Postgres)

```bash
docker compose up --build
```

Then hit http://localhost:8000/docs .

## Docker Hub

**Repository:** [https://hub.docker.com/r/andrewgaertner/module12-fastapi](https://hub.docker.com/r/andrewgaertner/module12-fastapi)

```bash
docker pull andrewgaertner/module12-fastapi:latest
docker run --rm -p 8000:8000 \
  -e DATABASE_URL=sqlite:///./app.db \
  -e SECRET_KEY=local-run-secret \
  andrewgaertner/module12-fastapi:latest
```

## GitHub Actions CI/CD

Workflow: [`.github/workflows/ci-cd.yml`](.github/workflows/ci-cd.yml)

1. Spin up Postgres  
2. Run unit + integration tests  
3. On `main`, build the image, Trivy-scan it, push `:latest` + commit SHA to Docker Hub  

### Secrets you need in the repo

| Secret | What it is |
|--------|------------|
| `DOCKERHUB_USERNAME` | Docker Hub username |
| `DOCKERHUB_TOKEN` | Docker Hub access token |

Settings → Secrets and variables → Actions.

## Screenshots for submission

Drop these into `docs/screenshots/`:

1. Green GitHub Actions run  
2. Browser at `/docs` showing register / login / calculations working  



## What’s next

Module 13 adds the front-end on top of this API.
