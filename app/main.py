"""Punto d'ingresso dell'app FastAPI di CineMood."""

from fastapi import FastAPI

app = FastAPI(title="CineMood")


@app.get("/health")
def health() -> dict[str, str]:
    """Health check: dice che il processo è vivo (lo useranno anche Render e la CI)."""
    return {"status": "ok"}
