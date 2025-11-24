import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.scripts.init_db import get_db_engine
from app.infrastructure.database.orm.incident_status_orm import IncidentStatus
from app.infrastructure.database.orm.incident_type_orm import IncidentType
from app.infrastructure.database.orm.inference_model_type_orm import InferenceModelType
from sqlalchemy.orm import sessionmaker


async def seed_incident_status(session: AsyncSession):
    """Seed incident status catalog"""
    # Check if data already exists
    result = await session.execute(select(IncidentStatus))
    if result.scalars().first() is not None:
        print("✓ Incident status data already exists")
        return
    
    statuses = [
        IncidentStatus(idincident_status=1, status_name="pending", description="Pending review"),
        IncidentStatus(idincident_status=2, status_name="in_progress", description="Being reviewed"),
        IncidentStatus(idincident_status=3, status_name="resolved", description="Issue resolved"),
        IncidentStatus(idincident_status=4, status_name="closed", description="Case closed"),
    ]
    
    session.add_all(statuses)
    await session.commit()
    print(f"✓ Inserted {len(statuses)} incident statuses")


async def seed_incident_type(session: AsyncSession):
    """Seed incident type catalog"""
    # Check if data already exists
    result = await session.execute(select(IncidentType))
    if result.scalars().first() is not None:
        print("✓ Incident type data already exists")
        return
    
    types = [
        IncidentType(id_incident=1, name="flood", description="Flood incident"),
        IncidentType(id_incident=2, name="fire", description="Fire incident"),
        IncidentType(id_incident=3, name="accident", description="Traffic accident"),
        IncidentType(id_incident=4, name="other", description="Other incidents"),
    ]
    
    session.add_all(types)
    await session.commit()
    print(f"✓ Inserted {len(types)} incident types")


async def seed_inference_model_type(session: AsyncSession):
    """Seed inference model type catalog"""
    # Check if data already exists
    result = await session.execute(select(InferenceModelType))
    if result.scalars().first() is not None:
        print("✓ Inference model type data already exists")
        return
    
    model_types = [
        InferenceModelType(idinference_model_type=1, name="classification", description="Image classification model"),
        InferenceModelType(idinference_model_type=2, name="detection", description="Object detection model"),
        InferenceModelType(idinference_model_type=3, name="segmentation", description="Image segmentation model"),
    ]
    
    session.add_all(model_types)
    await session.commit()
    print(f"✓ Inserted {len(model_types)} inference model types")

async def seed_label_model(session: AsyncSession):
    """Seed label model catalog"""
    from app.infrastructure.database.orm.label_model_orm import LabelModel
    result = await session.execute(select(LabelModel))
    existing = result.scalars().all()
    if existing:
        print("✓ Label model data already exists")
        return
    labels = [
        LabelModel(idlabel_model=1, label_name="flooded"),
        LabelModel(idlabel_model=2, label_name="non_flooded"),
        LabelModel(idlabel_model=3, label_name="uncertain"),
    ]
    session.add_all(labels)
    await session.commit()
    print(f"✓ Inserted {len(labels)} label models")

async def seed_inference_model(session: AsyncSession):
    """Seed a default inference model referencing classification type"""
    from app.infrastructure.database.orm.inference_model_orm import InferenceModel
    result = await session.execute(select(InferenceModel))
    row = result.scalars().first()
    if row:
        print("✓ Inference model already exists")
        return
    model = InferenceModel(idinference_model=1, model_name="primary", model_version="1.0", inference_model_type_id=1)
    session.add(model)
    await session.commit()
    print("✓ Inserted default inference model")


async def main():
    """Seed all catalog tables with initial data"""
    print("Starting data seeding...")
    
    engine = get_db_engine()
    AsyncSessionFactory = sessionmaker(
        bind=engine,
        expire_on_commit=False,
        class_=AsyncSession,
    )
    
    async with AsyncSessionFactory() as session:
        await seed_incident_status(session)
        await seed_incident_type(session)
    await seed_inference_model_type(session)
    await seed_label_model(session)
    await seed_inference_model(session)
    
    await engine.dispose()
    print("✓ Data seeding completed successfully!")


if __name__ == "__main__":
    asyncio.run(main())
