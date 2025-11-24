import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.api.routes import router as api_router
from app.scripts.init_db import ensure_database_exists, ensure_tables_exist, seed_initial_data, dispose_engines
from app.config.dependencies import engine as app_engine
from app.config.storage_config import StorageConfig
from app.workers.sync_worker import SyncWorker
from app.config.logger import get_logger

logger = get_logger(__name__)
sync_worker = SyncWorker(interval_seconds=30)

@asynccontextmanager
async def lifespan(app: FastAPI):
    StorageConfig.ensure_dirs()
    
    await ensure_database_exists()
    await ensure_tables_exist()
    await seed_initial_data()
    
    asyncio.create_task(sync_worker.start())
    logger.info("Application startup complete")
    
    yield
    
    sync_worker.stop()
    
    try:
        await dispose_engines()
    except Exception:
        pass
    try:
        await app_engine.dispose()
    except Exception:
        pass
    
    logger.info("Application shutdown complete")


app = FastAPI(title="Report Service", lifespan=lifespan)

app.include_router(api_router)
@app.get("/healthz")
async def healthz():
    return {"status": "ok"}