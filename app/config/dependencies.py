import os
from typing import AsyncGenerator
from functools import lru_cache
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
from fastapi import Depends

# Domain & infrastructure imports for DI
from app.domain.interfaces import (
    IReportRepository,
    ITelegramUserRepo,
    IIncidentTypeRepo,
    IIncidentStatusRepo,
    IFileStorage,
    IVisualizerNotifier,
)
from app.infrastructure.database.repositories import (
    ReportRepository,
    TelegramUserRepository,
    IncidentTypeRepository,
    IncidentStatusRepository,
)
from app.infrastructure.storage.sftp_file_storage import SFTPFileStorage
from app.infrastructure.external import VisualizerNotifier
from app.use_cases import SaveReportUseCase, ListReportsUseCase
from app.infrastructure.database.repositories import ClassificationResultRepository, LabelModelRepository, InferenceModelRepository

# Force override system environment variables with .env values
load_dotenv(override=True)

# Build MySQL async URL from individual env vars if DATABASE_URL not provided
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    db_user = os.getenv("DB_USER", "root")
    db_pass = os.getenv("DB_PASSWORD", "password")
    db_host = os.getenv("DB_HOST", "127.0.0.1")
    db_port = os.getenv("DB_PORT", "3306")
    db_name = os.getenv("DB_NAME", "report_service")
    DATABASE_URL = f"mysql+aiomysql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"  # noqa: E501

# Debug: Verify DATABASE_URL is correct before creating engine
if not DATABASE_URL or not DATABASE_URL.startswith(("mysql", "postgresql", "sqlite")):
    raise ValueError(f"Invalid DATABASE_URL: {DATABASE_URL!r}. Expected mysql+aiomysql://... but got something else")

engine = create_async_engine(DATABASE_URL, echo=os.getenv("SQL_ECHO", "false").lower() == "true")
AsyncSessionFactory = sessionmaker(
    bind=engine,
    expire_on_commit=False,
    class_=AsyncSession,
)

async def get_session() -> AsyncGenerator[AsyncSession, None]:
    session: AsyncSession = AsyncSessionFactory()
    try:
        yield session
    finally:
        await session.close()

# -----------------------------
# Repository providers
# -----------------------------
def get_report_repository(session: AsyncSession = Depends(lambda: None)) -> IReportRepository:  # type: ignore
    # Note: session will be injected in use case providers; when called directly in routes, pass session explicitly.
    return ReportRepository(session)

def get_telegram_user_repository(session: AsyncSession = Depends(lambda: None)) -> ITelegramUserRepo:  # type: ignore
    return TelegramUserRepository(session)

def get_incident_type_repository(session: AsyncSession = Depends(lambda: None)) -> IIncidentTypeRepo:  # type: ignore
    return IncidentTypeRepository(session)

def get_incident_status_repository(session: AsyncSession = Depends(lambda: None)) -> IIncidentStatusRepo:  # type: ignore
    return IncidentStatusRepository(session)

# -----------------------------
# File storage provider (singleton)
# -----------------------------
@lru_cache
def get_file_storage() -> IFileStorage:
    from app.infrastructure.storage.storage_adapter import StorageAdapter
    return StorageAdapter()

# -----------------------------
# Visualizer notifier provider (singleton)
# -----------------------------
@lru_cache
def get_visualizer_notifier() -> IVisualizerNotifier:
    notify_url = os.getenv("FRONTEND_SSE_NOTIFY_URL", "http://localhost:3000")
    timeout = float(os.getenv("VISUALIZER_NOTIFY_TIMEOUT", "5.0"))
    return VisualizerNotifier(base_url=notify_url, timeout=timeout)

# -----------------------------
# Use case providers
# -----------------------------
async def get_save_report_use_case(session: AsyncSession = Depends(get_session)) -> SaveReportUseCase:
    # Repositories for classification results and labels will be imported lazily inside use case after report persistence
    return SaveReportUseCase(
        report_repo=ReportRepository(session),
        telegram_user_repo=TelegramUserRepository(session),
        incident_type_repo=IncidentTypeRepository(session),
        incident_status_repo=IncidentStatusRepository(session),
        file_storage=get_file_storage(),
        visualizer_notifier=get_visualizer_notifier(),
    )

async def get_list_reports_use_case(session: AsyncSession = Depends(get_session)) -> ListReportsUseCase:
    return ListReportsUseCase(session)

__all__ = [
    "engine",
    "get_session",
    # repos
    "get_report_repository",
    "get_telegram_user_repository",
    "get_incident_type_repository",
    "get_incident_status_repository",
    # storage
    "get_file_storage",
    # visualizer
    "get_visualizer_notifier",
    # use cases
    "get_save_report_use_case",
    "get_list_reports_use_case",
]
