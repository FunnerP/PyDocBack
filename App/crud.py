from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List, Optional

from App import models, schemas
from App.utils import calculate_takings_for_day, is_within_day
from config import settings


def create_schedule(db: Session, schedule_data: schemas.ScheduleCreate) -> models.Schedule:
    db_schedule = models.Schedule(
        user_id=schedule_data.user_id,
        med_name=schedule_data.med_name,
        freq_minutes=schedule_data.freq_minutes,
        dur_type=schedule_data.dur_type,
        dur_days=schedule_data.dur_days,
        is_active=True
    )
    db.add(db_schedule)
    db.commit()
    db.refresh(db_schedule)

    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    taking_times = calculate_takings_for_day(today, schedule_data.frequency_minutes)
    for taking_time in taking_times:
        db_taking = models.Taking(
            schedule_id=db_schedule.id,
            taken_time=taking_time,
            is_taken=False
        )
        db.add(db_taking)

    db.commit()

    return db_schedule

def get_schedules_by_user(db: Session, user_id: str) -> List[int]:
    schedules = db.query(models.Schedule).filter(
        models.Schedule.user_id == user_id,
        models.Schedule.is_active == True
    ).all()
    return [s.id for s in schedules]


def get_schedule_by_id(db: Session, schedule_id: int, user_id: str) -> Optional[models.Schedule]:
    return db.query(models.Schedule).filter(
        models.Schedule.id == schedule_id,
        models.Schedule.user_id == user_id
    ).first()


def get_next_takings(db: Session, user_id: str) -> List[dict]:
    now = datetime.now()
    period_end = now + timedelta(minutes=settings.NEXT_TAKINGS_PERIOD_MINUTES)
    schedules = db.query(models.Schedule).filter(
        models.Schedule.user_id == user_id,
        models.Schedule.is_active == True
    ).all()
    active_schedules = []
    for schedule in schedules:
        if schedule.dur_type == models.TreatmentDurationType.PERMANENT:
            active_schedules.append(schedule)
        else:
            created_at = schedule.created_at
            if created_at + timedelta(days=schedule.duration_days) > now:
                active_schedules.append(schedule)

    next_takings = []

    # for schedule in active_schedules:
    #     # Ищем непринятые приемы в ближайший период
    #     takings = db.query(models.Taking).filter(
    #         models.Taking.schedule_id == schedule.id,
    #         models.Taking.is_taken == False,
    #         models.Taking.taken_time >= now,
    #         models.Taking.taken_time <= period_end
    #     ).order_by(models.Taking.taken_time).all()
    #     for taking in takings[:1]:  # Берем только ближайший прием для каждого расписания
    #         if is_within_day(taking.taken_time):
    #             next_takings.append({
    #                 "schedule_id": schedule.id,
    #                 "med_name": schedule.medicine_name,
    #                 "taking_id": taking.id,
    #                 "taken_time": taking.taken_time,
    #                 "minutes_until_taking": int((taking.taken_time - now).total_seconds() / 60)
    #             })
    # next_takings.sort(key=lambda x: x["taken_time"])

    return next_takings

def regenerate_daily_takings(db: Session):
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    schedules = db.query(models.Schedule).filter(
        models.Schedule.is_active == True
    ).all()
    for schedule in schedules:
        existing = db.query(models.Taking).filter(
            models.Taking.schedule_id == schedule.id,
            models.Taking.taken_time >= today,
            models.Taking.taken_time < today + timedelta(days=1)
        ).first()
        if not existing:
            taking_times = calculate_takings_for_day(today, schedule.frequency_minutes)
            for taking_time in taking_times:
                db_taking = models.Taking(
                    schedule_id=schedule.id,
                    taken_time=taking_time,
                    is_taken=False
                )
                db.add(db_taking)

    db.commit()