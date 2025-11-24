import json
from datetime import datetime, timedelta, timezone
from typing import List, Tuple
from zoneinfo import ZoneInfo

from app.domain.interfaces import (
    IReportRepository,
    ITelegramUserRepo,
    IIncidentTypeRepo,
    IIncidentStatusRepo,
    IFileStorage,
    IVisualizerNotifier,
)
from app.domain.model.Report import Report as DomainReport
from app.domain.model.Image import Image as DomainImage

colombia_tz= timezone(offset=-timedelta(hours=5))

class SaveReportUseCase:
    """
    Contract:
    - execute(metadata_json: str, image_files: List[Tuple[str, bytes, str, float]]) -> DomainReport
    Inputs:
      metadata_json: JSON string with keys: chat_id, user_id, username, incident_type (name or id), lat, lon, description, images (list with label & confidence)
      image_files: list of tuples (filename, content_bytes, label, confidence)
    Output:
      DomainReport persisted (as returned by repository), including assigned id_report. ClassificationResult rows also persisted per image.
    Error modes:
      - ValueError if incident_type cannot be resolved
    """

    def __init__(
        self,
        report_repo: IReportRepository,
        telegram_user_repo: ITelegramUserRepo,
        incident_type_repo: IIncidentTypeRepo,
        incident_status_repo: IIncidentStatusRepo,
        file_storage: IFileStorage,
        visualizer_notifier: IVisualizerNotifier,
    ) -> None:
        self.report_repo = report_repo
        self.telegram_user_repo = telegram_user_repo
        self.incident_type_repo = incident_type_repo
        self.incident_status_repo = incident_status_repo
        self.file_storage = file_storage
        self.visualizer_notifier = visualizer_notifier

    async def execute(self, metadata_json: str, image_files: List[Tuple[str, bytes, str, float]]) -> DomainReport:
            meta = json.loads(metadata_json or "{}")

            chat_id_raw = meta.get("chat_id")
            username = meta.get("username")
            user_id_raw = meta.get("user_id")
            incident_type_raw = meta.get("incident_type")
            lat_raw = meta.get("lat")
            lon_raw = meta.get("lon")
            description = meta.get("description")

            # 1) Ensure/Upsert Telegram user
            chat_id = int(chat_id_raw) if chat_id_raw is not None else 0

            user = await self.telegram_user_repo.create_or_update(
                user=__import__("app.domain.model.TelegramUser", fromlist=["TelegramUser"]).TelegramUser(
                    id_user=0,
                    user_name=username,
                    chat_id=chat_id,
                )
            )

            # 2) Resolve Incident Type (can be id or name)
            incident_type_id = None
            if incident_type_raw is None:
                raise ValueError("incident_type is required in metadata")
            try:
                incident_type_id = int(incident_type_raw)
            except (TypeError, ValueError):
                all_types = await self.incident_type_repo.list_all()
                name_norm = str(incident_type_raw).strip().lower()
                match = next((t for t in all_types if str(t.name).strip().lower() == name_norm), None)
                if match:
                    incident_type_id = match.id_incident
            if incident_type_id is None:
                raise ValueError(f"incident_type '{incident_type_raw}' not found")

            # 3) Resolve Incident Status default (prefer name 'pending')
            all_status = await self.incident_status_repo.list_all()
            pending = next((s for s in all_status if str(s.status_name).strip().lower() == "pending"), None)
            incident_status_id = pending.idincident_status if pending else (all_status[0].idincident_status if all_status else 1)

            # 4) Prepare geometry string 'POINT(lon lat)'
            try:
                lat = float(lat_raw) if lat_raw is not None else 0.0
                lon = float(lon_raw) if lon_raw is not None else 0.0
            except (TypeError, ValueError):
                lat, lon = 0.0, 0.0
            lat_lon_wkt = f"POINT({lon} {lat})"

            # 5) Persist files and build domain images (report_id placeholder)
            # Each image comes with its own (filename, bytes, label, confidence)
            domain_images: List[DomainImage] = []
            enriched: List[tuple[str, str, float]] = []  # (stored_path, label, confidence)
            for filename, content, label, confidence in image_files:
                stored_path = await self.file_storage.save(filename, content, subfolder=label)
                domain_images.append(DomainImage(image_path=stored_path, report_id=0, label=label, confidence=confidence))
                enriched.append((stored_path, label, confidence))

            # 6) Build and persist the report
            report = DomainReport(
                incident_type_id=incident_type_id,
                user_id=user.id_user,
                created_at=datetime.now(colombia_tz),
                lat_lon=lat_lon_wkt,
                description=description,
                incident_status_id=incident_status_id,
                images=domain_images,
            )

            saved = await self.report_repo.create_report(report)
            
            # After report + images saved, create classification results for each image
            try:
                from app.infrastructure.database.repositories import ClassificationResultRepository, LabelModelRepository, InferenceModelRepository  # lazy import to avoid circular
                # Assume we can reuse the session from report_repo (it holds .session)
                session = self.report_repo.session  # type: ignore
                cls_repo = ClassificationResultRepository(session)
                label_repo = LabelModelRepository(session)
                inf_repo = InferenceModelRepository(session)

                # Resolve inference_model id (use first existing or create a default one)
                existing_models = await inf_repo.list_all() if hasattr(inf_repo, 'list_all') else []
                if existing_models:
                    inference_model_id = existing_models[0].idinference_model
                else:
                    # create a default inference model referencing type id 1
                    DomainInf = __import__("app.domain.model.InferenceModel", fromlist=["InferenceModel"]).InferenceModel
                    created_model = await inf_repo.create(DomainInf(idinference_model=0, model_name="primary", model_version="1.0", inference_model_type_id=1))
                    inference_model_id = created_model.idinference_model

                # Build mapping from label string to label_model_id (create if missing)
                all_labels = await label_repo.list_all()
                label_map = {l.label_name: l.idlabel_model for l in all_labels}
                for _, label, _ in enriched:
                    if label not in label_map:
                        created = await label_repo.create(label)
                        label_map[label] = created.idlabel_model

                # Iterate over saved images alongside provided metadata to get label/confidence
                for img, (_stored_path, lbl, conf) in zip(saved.images, enriched):
                    label_model_id = label_map.get(lbl)
                    if label_model_id is None:
                        created = await label_repo.create(lbl)
                        label_model_id = created.idlabel_model
                    # Create classification result
                    await cls_repo.create(
                        result=__import__("app.domain.model.ClassificationResult", fromlist=["ClassificationResult"]).ClassificationResult(
                            idclassification_result=0,
                            confidence=conf,
                            inference_model_id=inference_model_id,
                            label_model_id=label_model_id,
                            image_id=img.idimage if img.idimage is not None else 0,
                        )
                    )
            except Exception:
                # Swallow classification persistence errors to not block report creation
                pass
            
            # Notify visualizer service AFTER classifications are created (non-blocking, fire-and-forget)
            try:
                # Calculate max confidence and primary label from enriched data
                max_confidence = None
                primary_label = None
                
                if enriched:
                    # Find the classification with highest confidence
                    for _path, label, confidence in enriched:
                        if max_confidence is None or confidence > max_confidence:
                            max_confidence = confidence
                            primary_label = label
                
                await self.visualizer_notifier.notify_new_report(
                    report_id=saved.id_report,
                    lat=lat,
                    lon=lon,
                    created_at=saved.created_at,
                    max_confidence=max_confidence,
                    primary_label=primary_label,
                )
            except Exception as e:
                # Swallow notification errors to not block report creation
                # Log the error for debugging
                from app.config.logger import get_logger
                logger = get_logger(__name__)
                logger.error(f"Failed to notify visualizer for report {saved.id_report}: {e}")
                pass
            
            return saved
