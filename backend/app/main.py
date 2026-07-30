from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import situations, query, profile, agent

app = FastAPI(title="Life Assistant AI", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(situations.router)
app.include_router(query.router)
app.include_router(profile.router)
app.include_router(agent.router)


@app.get("/health")
def health():
    return {"status": "ok"}
