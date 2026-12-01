import asyncio
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from scalar_fastapi import get_scalar_api_reference

from application.readings.sampler import SimulationSampler
from infrastructure.db import SessionLocal
from infrastructure.settings import settings
from interfaces.api import devices
from interfaces.api.actuators import router as actuators_router
from interfaces.api.alerts import router as alerts_router
from interfaces.api.automation import router as automation_router
from interfaces.api.commands import router as commands_router
from interfaces.api.health import router as health_router
from interfaces.api.overview import router as overview_router
from interfaces.api.sensors import router as sensors_router
from interfaces.api.ws import router as ws_router


async def _sample_loop(stop: asyncio.Event) -> None:
    while not stop.is_set():
        db = SessionLocal()
        try:
            sampler = SimulationSampler(db)
            sampler.run_once(datetime.now(timezone.utc))
        except Exception as err:
            print(f"[SAMPLER] Error during tick: {err}")
        finally:
            db.close()

        try:
            await asyncio.wait_for(stop.wait(), timeout=2.0)
        except TimeoutError:
            continue


@asynccontextmanager
async def lifespan(app: FastAPI):
    stop_event = asyncio.Event()
    task = asyncio.create_task(_sample_loop(stop_event))
    yield
    stop_event.set()
    await task


app = FastAPI(
    title="Smart Greenhouse API",
    version="0.1.0",
    docs_url=None,
    redoc_url=None,
    lifespan=lifespan,
)

origins = [origin.strip() for origin in settings.cors_origins.split(",")]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, prefix="/api")
app.include_router(ws_router)
app.include_router(sensors_router)
app.include_router(devices.router)
app.include_router(automation_router)
app.include_router(overview_router)
app.include_router(alerts_router)
app.include_router(commands_router)
app.include_router(actuators_router)


@app.get("/")
def root():
    return {
        "message": "Smart Greenhouse API",
        "api_reference": "/scalar",
        "openapi": "/openapi.json",
    }


@app.get("/scalar", include_in_schema=False)
def scalar_html():
    return get_scalar_api_reference(
        openapi_url=app.openapi_url,
        title=app.title,
    )