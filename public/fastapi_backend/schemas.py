"""Pydantic schemas for request/response validation"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field

from models import CallStatus, Sentiment


class PacketReceiveRequest(BaseModel):
    """Audio packet ingestion request"""
    sequence: int = Field(..., ge=0, description="Packet sequence number")
    data: str = Field(..., description="Base64 encoded audio chunk")
    timestamp: float = Field(..., description="Packet timestamp")
    total_packets: int = Field(default=1, ge=1, description="Total expected packets")


class CallCreateRequest(BaseModel):
    """Call creation request"""
    call_id: str = Field(..., description="Unique call identifier")
    total_packets: int = Field(default=1, ge=1, description="Expected total packets")


class CallResponse(BaseModel):
    """Call response model"""
    id: str
    status: CallStatus
    created_at: datetime
    updated_at: datetime
    
    # Processing metadata
    total_packets: int
    received_packets: int
    missing_packets: Optional[str] = None
    
    # AI results
    transcription: Optional[str] = None
    sentiment: Optional[Sentiment] = None
    confidence_score: Optional[float] = None
    
    # Retry info
    retry_count: int
    next_retry_at: Optional[datetime] = None
    
    # Timestamps
    started_processing_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    processing_duration: Optional[float] = None
    
    class Config:
        from_attributes = True


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    timestamp: datetime
    version: str = "1.0.0"
