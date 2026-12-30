import asyncio
from contextlib import asynccontextmanager, suppress

from fastapi import FastAPI

from app.api.dashboard import router as dashboard_router
from app.api.health import router as health_router
from app.core.config import settings
from app.core.database import Base, SessionLocal, engine
from app.services.metrics import run_sampler, sample
from app.services.rules import evaluate
from app.services.seed import seed


def check_rules(values: dict[str, float]) -> None:
    with SessionLocal() as db:
        evaluate(db, values)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        seed(db)
    sample(cpu_interval=0.1)
    sampler = asyncio.create_task(run_sampler(check_rules))
    yield
    sampler.cancel()
    with suppress(asyncio.CancelledError):
        await sampler


app = FastAPI(title=settings.app_name, version=settings.version, lifespan=lifespan)
app.include_router(health_router, prefix="/api")
app.include_router(dashboard_router, prefix="/api")
