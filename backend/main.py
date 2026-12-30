from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from lifespan import lifespan

from src.routers import auth_router, profile_section_router, job_router

app = FastAPI(
    title= "Personalized CV Generator",
    description= "Provides an agentic support to generate resume on demand for the required job post",
    version="0.1.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(auth_router)
app.include_router(profile_section_router)
app.include_router(job_router)