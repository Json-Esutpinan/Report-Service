import httpx
from datetime import datetime
from typing import Optional
from app.domain.interfaces.IVisualizerNotifier import IVisualizerNotifier
from app.config.logger import get_logger

logger = get_logger(__name__)


class VisualizerNotifier(IVisualizerNotifier):
    """HTTP implementation of IVisualizerNotifier using httpx."""

    def __init__(self, base_url: str, timeout: float = 5.0):
        """
        Initialize the visualizer notifier.
        
        Args:
            base_url: Base URL of the visualizer service (e.g., "http://localhost:3000")
            timeout: Request timeout in seconds
        """
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    async def notify_new_report(
        self,
        report_id: int,
        lat: float,
        lon: float,
        created_at: datetime,
        max_confidence: Optional[float] = None,
        primary_label: Optional[str] = None,
    ) -> bool:
        """
        Notify the visualizer service of a new report via HTTP POST.
        
        Args:
            report_id: ID of the created report
            lat: Latitude coordinate
            lon: Longitude coordinate
            created_at: Timestamp of report creation
            max_confidence: Highest classification confidence (optional)
            primary_label: Primary classification label (optional)
            
        Returns:
            bool: True if notification succeeded, False otherwise
        """
        try:
            # Build payload matching current format
            payload = {
                "items": [{
                    "id_report": report_id,
                    "confidence": max_confidence,
                    "created_at": created_at.isoformat(),
                    "lat": lat,
                    "lon": lon,
                    "label": primary_label,
                }]
            }
            
            # Send HTTP POST to visualizer
            notify_url = f"{self.base_url}"
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(notify_url, json=payload)
                response.raise_for_status()
                logger.info(f"Successfully notified visualizer for report {report_id}")
                return True
                
        except Exception as e:
            logger.error(f"Failed to notify visualizer for report {report_id}: {e}")
            return False
