"""Import API router for bulk data ingestion"""
from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
import logging

from .vehicle_importer import VehicleImporter
from .telemetry_importer import TelemetryImporter
from .base_importer import ImportResult

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/import", tags=["import"])


async def get_db():
    """Dependency - replace with actual session factory"""
    raise NotImplementedError("Wire your DB session here")
    yield  # type: ignore


@router.post("/vehicles/csv", response_model=dict)
async def import_vehicles_csv(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    if not file.filename or not file.filename.endswith((".csv", ".CSV")):
        raise HTTPException(400, "Only CSV files accepted")

    content = (await file.read()).decode("utf-8")
    importer = VehicleImporter(db)

    if len(content) > 10_000_000:
        background_tasks.add_task(importer.import_csv, content)
        return {"status": "processing", "message": "Large file queued for background import"}
    else:
        result = await importer.import_csv(content)
        return {"status": "completed", **result.to_dict()}


@router.post("/vehicles/json", response_model=dict)
async def import_vehicles_json(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    if not file.filename or not file.filename.endswith((".json", ".JSON")):
        raise HTTPException(400, "Only JSON files accepted")

    content = (await file.read()).decode("utf-8")
    importer = VehicleImporter(db)
    result = await importer.import_json(content)
    return {"status": "completed", **result.to_dict()}


@router.post("/telemetry/csv", response_model=dict)
async def import_telemetry_csv(
    file: UploadFile = File(...),
    session_id: int = Form(...),
    db: AsyncSession = Depends(get_db),
):
    if not file.filename or not file.filename.endswith((".csv", ".CSV")):
        raise HTTPException(400, "Only CSV files accepted")

    content = (await file.read()).decode("utf-8")
    importer = TelemetryImporter(db)
    result = await importer.import_csv(content, session_id=session_id)
    return {"status": "completed", **result.to_dict()}


@router.post("/telemetry/json", response_model=dict)
async def import_telemetry_json(
    file: UploadFile = File(...),
    session_id: int = Form(None),
    db: AsyncSession = Depends(get_db),
):
    if not file.filename or not file.filename.endswith((".json", ".JSON")):
        raise HTTPException(400, "Only JSON files accepted")

    content = (await file.read()).decode("utf-8")
    importer = TelemetryImporter(db)
    result = await importer.import_json(content, session_id=session_id)
    return {"status": "completed", **result.to_dict()}
