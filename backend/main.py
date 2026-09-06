from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routes import student, college, recommendation, constants
from backend.config import APP_NAME, APP_VERSION
from backend.database.db import init_db
from backend.data.seed import seed_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    seed_database()
    yield


app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description="College AI - Smart College Recommendation API for Indian Students",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(student.router, prefix="/student")
app.include_router(college.router, prefix="/colleges")
app.include_router(recommendation.router, prefix="/recommend")
app.include_router(constants.router, prefix="")


@app.get("/")
def root():
    return {
        "message": f"Welcome to {APP_NAME} API",
        "version": APP_VERSION,
        "docs": "/docs",
    }
