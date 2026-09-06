# College AI

> Smart College Selection Guidance App for Indian Students after 12th Grade

## What is College AI?

College AI is a mobile + web app that helps Indian students find the perfect college based on their:
- HSC / 12th Grade percentage
- Stream (PCM, PCB, PCMB, Commerce, Arts)
- Preferred branches/courses
- Entrance exam ranks (JEE, NEET, MHT-CET, BITSAT, CLAT, etc.)
- Preferred locations (all Indian states & UTs)
- Annual budget

It provides a **ranked list of matching colleges** with real community insights including the **harsh truths** about each college.

---

## Tech Stack

| Layer | Technology |
|-------|------------|
| Mobile App | Flutter (Dart) |
| Web Frontend | HTML / CSS / JavaScript |
| Backend API | Python FastAPI |
| Database | SQLite (dev) / PostgreSQL (prod) |
| Recommendation | Weighted matching algorithm with caching |
| Containerization | Docker & Docker Compose |

---

## Project Structure

```
college-ai/
├── backend/                    # Python FastAPI backend
│   ├── main.py                 # App entry point with lifespan
│   ├── config.py               # Configuration
│   ├── requirements.txt        # Python dependencies
│   ├── models/                 # Pydantic schemas
│   ├── routes/                 # API routes (student, college, recommendation, constants)
│   ├── services/               # Business logic + caching
│   ├── data/                   # Seed data (JSON) + constants
│   ├── database/               # SQLAlchemy ORM models + DB setup
│   └── tests/                  # Pytest tests
│
├── frontend/                   # Web frontend
│   ├── index.html              # Landing page
│   ├── form.html               # Student profile form
│   ├── results.html            # College results
│   ├── css/style.css           # Styles
│   └── js/                     # JavaScript (fetches data from API)
│
├── mobile/                     # Flutter mobile app
│   ├── lib/
│   │   ├── main.dart           # App entry point
│   │   ├── screens/            # UI screens
│   │   ├── widgets/            # Reusable widgets
│   │   ├── models/             # Data models
│   │   ├── services/           # API service + constants service
│   │   └── utils/              # Fallback constants & colors
│   └── pubspec.yaml
│
├── Dockerfile                  # Backend container
├── docker-compose.yml           # Dev setup (SQLite)
├── docker-compose.prod.yml      # Production setup (PostgreSQL)
├── nginx.conf                   # Nginx config for frontend
└── .gitlab-ci.yml               # CI/CD pipeline (test, build, docker)
```

---

## Key Improvements

- **Database Integration**: SQLAlchemy ORM with SQLite (dev) / PostgreSQL (prod)
- **Data Pipeline**: JSON seed data loaded on startup, expandable without code changes
- **Synced Data**: Constants (streams, branches, exams, states) served from `/constants` API — frontend and mobile fetch dynamically with fallback
- **Caching**: In-memory recommendation cache (5-min TTL) for repeated queries
- **26 Colleges**: Expanded from 15 to 26 with diverse coverage
- **Tests**: Pytest suite for API endpoints, recommendation logic, and data validation
- **Containerization**: Docker + docker-compose for dev and production

---

## Getting Started

### Backend (Local)

```bash
cd backend
pip install -r requirements.txt
uvicorn backend.main:app --reload --port 8000
```

API docs: `http://localhost:8000/docs`

### Backend (Docker)

```bash
docker-compose up --build
```

### Frontend

Open `frontend/index.html` in a browser, or serve with:

```bash
docker-compose up frontend
```

### Flutter App

```bash
cd mobile
flutter pub get
flutter run
```

> Make sure the backend is running before launching the app.

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Health check |
| GET | `/constants` | Get all constants (streams, branches, exams, states) |
| POST | `/student/profile` | Save student profile |
| GET | `/colleges/` | List all colleges |
| GET | `/colleges/search` | Search & filter colleges |
| GET | `/colleges/{id}` | Get college details |
| POST | `/recommend/` | Get ranked recommendations (cached) |

---

## Running Tests

```bash
cd backend
pip install pytest httpx
python -m pytest tests/ -v
```

---

## Recommendation Algorithm

| Factor | Weight |
|--------|--------|
| Exam rank vs cutoff | 30% |
| Budget vs fees | 25% |
| Branch preference match | 25% |
| Location preference | 20% |

IIT/NIT/IIIT/GFTI require HSC >= 75%.

---

## Deployment

For production with PostgreSQL:

```bash
docker-compose -f docker-compose.prod.yml up --build
```
