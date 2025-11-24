from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional


class IVisualizerNotifier(ABC):
    """Interface for notifying external visualizer service of new reports."""

    @abstractmethod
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
        Notify the visualizer service of a new report.
        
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
        pass
