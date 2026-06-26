from pydantic import BaseModel, Field, validator
from datetime import datetime, time
from typing import List, Optional
from enum import Enum

class DurType(str, Enum):
    PERMANENT = "permanent"
    PERIOD = "period"

class ScheduleCreate(BaseModel):
    med_name: str = Field(..., min_length=1, max_length=255)
    freq_minutes: int = Field(..., ge=60, le=1440)
    dur_type: DurType
    dur_days: Optional[int] = Field(None, ge=1)
    user_id: str = Field(..., min_length=1)

    @validator('dur_days')
    def validate_dur_days(cls, v, values):
        if values.get('dur_type') == DurType.PERIOD and v is None:
            raise ValueError('dur_days requires a value for PERIOD type')
        if values.get('dur_type') == DurType.PERMANENT and v is not None:
            raise ValueError('dur_days should be None for permanent type')
        return v

class TakingResponse(BaseModel):
    id: int
    taken_time: datetime
    is_taken: bool

    class Config:
        from_attributes = True

class ScheduleResponse(BaseModel):
    id: int
    user_id: str
    med_name: str
    freq_minutes: int
    dur_type: str
    dur_days: Optional[int]
    is_active: bool
    created_at: datetime
    takings: List[TakingResponse] = []

    class Config:
        from_attributes = True

class ScheduleIdResponse(BaseModel):
    schedule_id: int

class ScheduleListResponse(BaseModel):
    schedule_ids: List[int]

class NextTakingResponse(BaseModel):
    schedule_id: int
    med_name: str
    taking_id: int
    taken_time: datetime
    minutes_until_taking: int