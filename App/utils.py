from datetime import datetime, timedelta, time
from typing import List, Optional
import math

from config import settings

def round_time_to_minutes(dt: datetime, minutes: int = settings.ROUND_MINUTES) -> datetime:
    minutes_since_midnight = dt.hour * 60 + dt.minute
    rounded_minutes = math.ceil(minutes_since_midnight / minutes) * minutes
    rounded_time = dt.replace(hour=0, minute=0, second=0, microsecond=0)
    rounded_time += timedelta(minutes=rounded_minutes)

    return rounded_time

def is_within_day(dt: datetime) -> bool:
    hour = dt.hour
    return settings.DAY_START_HOUR <= hour < settings.DAY_END_HOUR

def get_next_taking_time(base_time: datetime, frequency_minutes: int,
                         day_start: int = settings.DAY_START_HOUR,
                         day_end: int = settings.DAY_END_HOUR) -> Optional[datetime]:
    current = base_time.replace(minute=0, second=0, microsecond=0)
    current = current.replace(hour=day_start)

    taking_times = []
    while current.hour < day_end:
        rounded_time = round_time_to_minutes(current)
        if is_within_day(rounded_time):
            taking_times.append(rounded_time)
        current += timedelta(minutes=frequency_minutes)

    return taking_times

def calculate_takings_for_day(schedule_date: datetime, frequency_minutes: int) -> List[datetime]:
    day_start = schedule_date.replace(hour=settings.DAY_START_HOUR, minute=0, second=0, microsecond=0)
    taking_times = []
    current = day_start
    while current.hour < settings.DAY_END_HOUR:
        rounded_time = round_time_to_minutes(current)

        if is_within_day(rounded_time):
            taking_times.append(rounded_time)

        current += timedelta(minutes=frequency_minutes)

    return taking_times

def minutes_until(target_time: datetime) -> int:
    now = datetime.now()
    diff = target_time - now
    return max(0, int(diff.total_seconds() / 60))