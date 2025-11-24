# Report Service - Storage Migration to SFTP

## Cambios Realizados

Se ha migrado el sistema de almacenamiento de archivos desde almacenamiento local (`LocalFileStorage`) a un servidor SFTP remoto (`SFTPFileStorage`).

## Configuración

### Variables de Entorno Requeridas

Agrega las siguientes variables a tu archivo `.env`:

```bash
# SFTP File storage configuration
SFTP_HOST=192.168.40.167
SFTP_PORT=22
SFTP_USER=ml_uploader
SFTP_PASSWORD=tu_contraseña_aqui
SFTP_BASE_PATH=/srv/ml_data
```

### Instalación de Dependencias

Ejecuta:
```bash
pip install -r requirements.txt
```

Se agregó la dependencia `asyncssh` para conexiones SFTP asíncronas.

## Arquitectura de Almacenamiento

### Estructura de Carpetas en SFTP

Los archivos se guardan en:
```
/srv/ml_data/
├── flooded/        # Imágenes clasificadas como inundación
├── non-flooded/    # Imágenes clasificadas como no inundación
└── uncertain/      # Imágenes con clasificación incierta
```

### Flujo de Datos

1. El POST request a `/api/reports` debe incluir:
   - `metadata_json`: JSON con campo `category` que puede ser:
     - `"flooded"`
     - `"non-flooded"`
     - `"uncertain"`
   - `imagen`: Archivos de imagen (multipart/form-data)

2. El sistema:
   - Extrae el campo `category` del JSON
   - Conecta al servidor SFTP (192.168.40.167:22)
   - Crea la carpeta correspondiente si no existe
   - Guarda las imágenes en `/srv/ml_data/{category}/`

### Ejemplo de Request

```bash
curl -X POST "http://localhost:8000/api/reports" \
  -F 'metadata_json={"chat_id": 123, "username": "user1", "incident_type": 1, "lat": 4.60971, "lon": -74.08175, "description": "Inundación", "category": "flooded"}' \
  -F "imagen=@photo1.jpg" \
  -F "imagen=@photo2.jpg"
```

## Archivos Modificados

### Nuevos Archivos
- `app/infrastructure/storage/sftp_file_storage.py`: Implementación SFTP

### Archivos Actualizados
- `app/domain/interfaces/IFileStorage.py`: Agregado parámetro `subfolder`
- `app/infrastructure/storage/local_file_storage.py`: Soporte para subcarpetas (retrocompatibilidad)
- `app/use_cases/save_report_use_case.py`: Extrae `category` y la pasa al storage
- `app/config/dependencies.py`: Cambiado a `SFTPFileStorage`
- `requirements.txt`: Agregado `asyncssh`
- `.env.example`: Agregadas variables SFTP

## Seguridad

⚠️ **Importante**: 
- La implementación actual usa `known_hosts=None` que desactiva la verificación de host key
- En producción, considera usar `known_hosts` con las claves del servidor SFTP
- Asegúrate de que `SFTP_PASSWORD` esté en `.env` y **nunca** comitees este archivo

## Rollback a LocalFileStorage

Si necesitas volver al almacenamiento local, edita `app/config/dependencies.py`:

```python
from app.infrastructure.storage.local_file_storage import LocalFileStorage

@lru_cache
def get_file_storage() -> IFileStorage:
    base_dir = os.getenv("UPLOAD_DIR", "uploads")
    return LocalFileStorage(base_dir)
```

## Testing

Para verificar la conexión SFTP:
```python
from app.infrastructure.storage.sftp_file_storage import SFTPFileStorage
import asyncio

async def test():
    storage = SFTPFileStorage()
    result = await storage.save("test.txt", b"Hello SFTP", subfolder="flooded")
    print(f"Archivo guardado en: {result}")

asyncio.run(test())
```
