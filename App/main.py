from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from App import models, schemas, crud
from App.database import engine, get_db
from config import settings

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Напоминания о приеме лекарств",
    description="Cервис для напоминания о приеме лекарств",
    version="0.0.1"
)

@app.post("/schedule", response_model=schemas.ScheduleIdResponse)
async def create_schedule(
        schedule_data: schemas.ScheduleCreate,
        db: Session = Depends(get_db)
):
    schedule = crud.create_schedule(db, schedule_data)
    return schemas.ScheduleIdResponse(schedule_id=schedule.id)

@app.get("/schedules", response_model=schemas.ScheduleListResponse)
async def get_schedules(
        user_id: str = Query(..., description="ID пользователя"),
        db: Session = Depends(get_db)
):
    schedule_ids = crud.get_schedules_by_user(db, user_id)
    return schemas.ScheduleListResponse(schedule_ids=schedule_ids)

@app.get("/schedule", response_model=schemas.ScheduleResponse)
async def get_schedule(
        user_id: str = Query(..., description="ID пользователя"),
        schedule_id: int = Query(..., description="ID расписания"),
        db: Session = Depends(get_db)
):
    schedule = crud.get_schedule_by_id(db, schedule_id, user_id)

    return schedule


@app.get("/next_takings", response_model=List[schemas.NextTakingResponse])
async def get_next_takings(
        user_id: str = Query(..., description="ID пользователя"),
        db: Session = Depends(get_db)
):
    next_takings = crud.get_next_takings(db, user_id)
    if not next_takings:
        return []

    return [schemas.NextTakingResponse(**taking) for taking in next_takings]


# @app.get("/health")
# async def health_check():
#     return {
#         "status": "Здоров",
#         "time": datetime.now().isoformat(),
#         "config": {
#             "day_start": settings.DAY_START_HOUR,
#             "day_end": settings.DAY_END_HOUR,
#             "round_minutes": settings.ROUND_MINUTES,
#             "next_takings_period": settings.NEXT_TAKINGS_PERIOD_MINUTES
#         }
#     }
#
# @app.post("/admin/regenerate_takings")
# async def regenerate_takings(db: Session = Depends(get_db)):
#     crud.regenerate_daily_takings(db)
#     return {"status": "success", "message": "Приемы созданы"}