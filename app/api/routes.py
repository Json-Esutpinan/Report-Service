from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from typing import List, Tuple

from app.use_cases import SaveReportUseCase, ListReportsUseCase

from app.config.dependencies import (
    get_save_report_use_case,
    get_list_reports_use_case,
)

router = APIRouter(prefix="/api", tags=["Reports"])

@router.post("/reports")
async def create_report(
    metadata_json: str = Form(..., description="JSON string with report metadata and per-image label/confidence list"),
    imagen: List[UploadFile] = File(default=[], description="List of image files to upload (same order as images array)"),
    uc: SaveReportUseCase = Depends(get_save_report_use_case),
):
    """
    Expected new metadata_json format:
    {
      "chat_id": 123,
      "username": "user1",
      "incident_type": "flooded",  # or id
      "lat": 4.60971,
      "lon": -74.08175,
      "description": "Texto",
      "images": [
         {"file_id": "abc1", "label": "flooded", "confidence": 0.92},
         {"file_id": "abc2", "label": "non_flooded", "confidence": 0.73}
      ]
    }
    The uploaded files (field name 'imagen') must match order and count of images list.
    """
    import json

    try:
        meta = json.loads(metadata_json)
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=400, detail=f"Invalid JSON in metadata_json: {str(e)}")

    images_meta = meta.get("images", [])
    if images_meta and not isinstance(images_meta, list):
        raise HTTPException(status_code=400, detail="'images' must be a list")

    if not images_meta and isinstance(meta.get("image"), dict):
        old = meta.get("image")
        flooded = [("flooded", meta.get("photo_confidence"))] * len(old.get("flooded", []))
        nonf = [("non_flooded", meta.get("photo_confidence"))] * len(old.get("non_flooded", []))
        uncert = [("uncertain", meta.get("photo_confidence"))] * len(old.get("uncertain", []))
        images_meta = [
            {"label": lbl, "confidence": conf if conf is not None else 0.0}
            for (lbl, conf) in (flooded + nonf + uncert)
        ]

    """ if len(images_meta) != len(imagen):
        raise HTTPException(status_code=400, detail=f"Image count mismatch: metadata has {len(images_meta)} entries, received {len(imagen)} file(s)") """

    files: List[Tuple[str, bytes, str, float]] = []
    for idx, (meta_img, upload) in enumerate(zip(images_meta, imagen)):
        if not upload.filename:
            raise HTTPException(status_code=400, detail=f"File at index {idx} missing filename")
        label = meta_img.get("label")
        confidence = meta_img.get("confidence")
        if label is None or confidence is None:
            raise HTTPException(status_code=400, detail=f"Image metadata at index {idx} requires 'label' and 'confidence'")
        try:
            confidence_val = float(confidence)
        except (TypeError, ValueError):
            raise HTTPException(status_code=400, detail=f"Invalid confidence value at index {idx}")
        content = await upload.read()
        files.append((upload.filename, content, str(label), confidence_val))

    try:
        saved = await uc.execute(metadata_json=metadata_json, image_files=files)
        
        return {
            "success": True,
            "id_report": saved.id_report,
            "image_count": len(files)
        }
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")


@router.get("/reports")
async def list_reports(uc: ListReportsUseCase = Depends(get_list_reports_use_case)):
    items = await uc.execute()
    return {"items": items}
