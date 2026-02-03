"""SQLAlchemy ORM models for the Voice-Bot microservice"""

from datetime import datetime
from enum import Enum as PyEnum
from sqlalchemy import (
    Column, String, DateTime, Float, Integer, Enum, Text,
    ForeignKey, UniqueConstraint, Index
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class CallStatus(str, PyEnum):
    """Call state machine states"""
    IN_PROGRESS = "IN_PROGRESS"
    PROCESSING_AI = "PROCESSING_AI"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    ARCHIVED = "ARCHIVED"


class Sentiment(str, PyEnum):
    """Sentiment analysis results"""
    POSITIVE = "POSITIVE"
    NEUTRAL = "NEUTRAL"
    NEGATIVE = "NEGATIVE"


class Call(Base):
    """Call record in the database"""
    __tablename__ = "calls"

    id = Column(String, primary_key=True, index=True)
    status = Column(Enum(CallStatus), default=CallStatus.IN_PROGRESS, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Processing metadata
    total_packets = Column(Integer, default=0)
    received_packets = Column(Integer, default=0)
    missing_packets = Column(Text, default="")  # JSON array of missing sequence numbers
    
    # AI Processing results
    transcription = Column(Text, nullable=True)
    sentiment = Column(Enum(Sentiment), nullable=True)
    confidence_score = Column(Float, nullable=True)
    
    # Retry tracking
    retry_count = Column(Integer, default=0)
    last_retry_at = Column(DateTime, nullable=True)
    next_retry_at = Column(DateTime, nullable=True)
    
    # Timestamps
    started_processing_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    processing_duration = Column(Float, nullable=True)  # seconds
    
    # Relationships
    packets = relationship("AudioPacket", back_populates="call", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_call_status_created', status, created_at),
        Index('idx_call_next_retry', next_retry_at),
    )


class AudioPacket(Base):
    """Audio packet data for a call"""
    __tablename__ = "audio_packets"

    id = Column(String, primary_key=True, index=True)
    call_id = Column(String, ForeignKey("calls.id"), nullable=False, index=True)
    sequence = Column(Integer, nullable=False)
    data = Column(Text, nullable=False)  # Base64 encoded audio chunk
    timestamp = Column(Float, nullable=False)
    received_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship
    call = relationship("Call", back_populates="packets")
    
    __table_args__ = (
        UniqueConstraint('call_id', 'sequence', name='uq_call_sequence'),
        Index('idx_packet_call_sequence', call_id, sequence),
    )


class ProcessingLog(Base):
    """Audit log for processing attempts"""
    __tablename__ = "processing_logs"

    id = Column(String, primary_key=True, index=True)
    call_id = Column(String, ForeignKey("calls.id"), nullable=False, index=True)
    attempt_number = Column(Integer, nullable=False)
    status = Column(String, nullable=False)  # 'success', 'failed', 'retry'
    error_message = Column(Text, nullable=True)
    duration_ms = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    __table_args__ = (
        Index('idx_log_call_created', call_id, created_at),
    )
