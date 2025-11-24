from app.domain.interfaces.IFileStorage import IFileStorage
from app.domain.interfaces.IReportRepository import IReportRepository
from app.domain.interfaces.IClassificationResultRepo import IClassificationResultRepo
from app.domain.interfaces.IImageRepo import IImageRepo
from app.domain.interfaces.IIncidentStatusRepo import IIncidentStatusRepo
from app.domain.interfaces.IIncidentTypeRepo import IIncidentTypeRepo
from app.domain.interfaces.IInferenceModelRepo import IInferenceModelRepo
from app.domain.interfaces.IInferenceModelTypeRepo import IInferenceModelTypeRepo
from app.domain.interfaces.ILabelModelRepo import ILabelModelRepo
from app.domain.interfaces.ITelegramUserRepo import ITelegramUserRepo
from app.domain.interfaces.IVisualizerNotifier import IVisualizerNotifier

__all__ = [
	"IFileStorage",
	"IReportRepository",
	"IClassificationResultRepo",
	"IImageRepo",
	"IIncidentStatusRepo",
	"IIncidentTypeRepo",
	"IInferenceModelRepo",
	"IInferenceModelTypeRepo",
	"ILabelModelRepo",
	"ITelegramUserRepo",
	"IVisualizerNotifier",
]
