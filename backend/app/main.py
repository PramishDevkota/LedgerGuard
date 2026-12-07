from fastapi import FastAPI
from fastapi import HTTPException

from sqlalchemy import text
from redis import Redis

from app.core.config import settings
from app.db.session import engine


app = FastAPI(
    title=settings.APP_NAME,
    version="0.1.0",
    description="Financial Operations Intelligence Platform"
)


@app.get("/")
def root():

    return {
        "message": "Welcome to LedgerGuard AI",
        "status": "running"
    }


@app.get("/health")
def health():

    return {
        "status": "healthy"
    }


@app.get("/ready")
def readiness():

    database_status = "healthy"
    redis_status = "healthy"

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

    except Exception:
        database_status = "unavailable"

    try:
        client = Redis.from_url(
            settings.REDIS_URL,
            socket_connect_timeout=2,
            socket_timeout=2
        )

        client.ping()
        client.close()

    except Exception:
        redis_status = "unavailable"

    if database_status != "healthy" or redis_status != "healthy":
        raise HTTPException(
            status_code=503,
            detail={
                "status": "not_ready",
                "database": database_status,
                "redis": redis_status
            }
        )

    return {
        "status": "ready",
        "database": database_status,
        "redis": redis_status
    }