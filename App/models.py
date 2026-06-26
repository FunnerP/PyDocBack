from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

from App.database import Base

class TreatmentDurationType(str, enum.Enum):
    PERMANENT = "permanent"
    PERIOD = "period"

class Schedule(Base):
    __tablename__ = "schedules"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True, nullable=False)
    med_name = Column(String, nullable=False)
    freq_mnt = Column(Integer, nullable=False)
    dur_type = Column(Enum(TreatmentDurationType), nullable=False)
    dur_days = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    is_active = Column(Boolean, default=True)
    takings = relationship("Taking", back_populates="schedule", cascade="all, delete-orphan")

class Taking(Base):
    __tablename__ = "takings"
    id = Column(Integer, primary_key=True, index=True)
    schedule_id = Column(Integer, ForeignKey("schedules.id"), nullable=False)
    taken_time = Column(DateTime, nullable=False)  # Время приема (округленное)
    is_taken = Column(Boolean, default=False)
    taken_at = Column(DateTime(timezone=True), nullable=True)  # Фактическое время приема
    schedule = relationship("Schedule", back_populates="takings")