# College AI

College AI ranks Indian colleges using a student’s exam results, preferred courses, location and annual budget. A FastAPI backend serves a browser interface and a Flutter client.

## Run locally

Use Python 3.11 and an activated virtual environment. Start the API from the repository root so Python can resolve the `backend` package.

```sh
python -m pip install -r backend/requirements.txt
python -m uvicorn backend.main:app --reload --port 8000
```

Open the [API explorer](http://localhost:8000/docs). In a second terminal at the repository root, serve the web client.

```sh
python -m http.server 8080 --bind 127.0.0.1 --directory frontend
```

Visit [localhost:8080](http://localhost:8080/) and try a sample profile. The browser uses [config.js](frontend/js/config.js) to select the API address.

## How results are calculated

The [recommendation route](backend/routes/recommendation.py) checks the cache, tries external college listings and falls back to the local database. Inspect the response’s `source` field to see which path supplied the results. External lookups can take longer than local queries.

| Factor | Maximum points |
| --- | ---: |
| Exam rank or score against cutoff | 30 |
| Annual fees against budget | 25 |
| Preferred course | 25 |
| Location | 20 |

The [scoring code](backend/services/recommendation.py) includes a simplified 75% HSC filter for some institutions. Treat scores as a shortlist. Confirm current eligibility, fees and cutoffs with the institution or counselling authority.

## Data and API

On startup, an empty database is populated from [colleges_seed.json](backend/data/colleges_seed.json). Editing the seed file leaves existing rows unchanged. To try a fresh dataset, point `DATABASE_URL` at a new SQLite file before starting the API.

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Health check |
| GET | `/constants` | Get all constants (streams, branches, exams, states) |
| POST | `/student/profile` | Save student profile |
| GET | `/colleges/` | List all colleges |
| GET | `/colleges/search` | Search & filter colleges |
| GET | `/colleges/{id}` | Get college details |
| POST | `/recommend/` | Get ranked recommendations (cached) |

## Tests

Run `python -m pytest backend/tests -q` from the repository root. The recommendation API test uses a simulated empty web result so it can test the database fallback without waiting for external sites.

## Other ways to run

- **Docker** — Run `docker compose up --build` from the root. The local stack uses ports 8000 and 8080. The database lives in a named volume. Back up existing data before switching from an older container.
- **Flutter** — The [mobile directory](mobile) contains Dart sources and a package manifest. In a Flutter project with the target platform configured, set `kBaseUrl` in [constants.dart](mobile/lib/utils/constants.dart) to an API address reachable from the device. Run `flutter pub get` followed by `flutter run`. On a physical phone, localhost points to the phone.
- **Deployment** — Review [the production Compose file](docker-compose.prod.yml) and [nginx.conf](nginx.conf) before use. Configure credentials, a compatible database driver and the API proxy for your host.
