"""
API Router for call management
Handles non-blocking audio packet ingestion and call processing
"""

import json
import logging
import uuid
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update

from database import get_db
from models import Call, CallStatus, AudioPacket, ProcessingLog
from schemas import CallCreateRequest, CallResponse, PacketReceiveRequest
from ai_service import ai_service, AIServiceError
from config import settings

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/v1/call", tags=["calls"])


@router.post("/stream/{call_id}", status_code=status.HTTP_202_ACCEPTED)
async def stream_audio_packet(
    call_id: str,
    request: PacketReceiveRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """
    Non-blocking audio packet ingestion endpoint.
    
    Returns 202 Accepted within <50ms.
    Validates packet order asynchronously (non-blocking).
    Queues AI processing in background.
    
    Args:
        call_id: Unique call identifier
        request: AudioPacket data
        
    Returns:
        202 Accepted response
    """
    
    try:
        # Get or create call record
        stmt = select(Call).where(Call.id == call_id)
        result = await db.execute(stmt)
        call = result.scalars().first()
        
        if not call:
            call = Call(id=call_id, status=CallStatus.IN_PROGRESS)
            db.add(call)
            await db.commit()
            logger.info(f"Created new call: {call_id}")
        
        # Create packet record
        packet_id = f"{call_id}-{request.sequence}"
        packet = AudioPacket(
            id=packet_id,
            call_id=call_id,
            sequence=request.sequence,
            data=request.data,
            timestamp=request.timestamp,
        )
        
        db.add(packet)
        
        # Update call packet count
        call.received_packets += 1
        call.updated_at = datetime.utcnow()
        
        await db.commit()
        
        logger.info(f"Received packet {packet_id} (sequence={request.sequence})")
        
        # Queue background tasks (don't wait for these)
        background_tasks.add_task(
            validate_packet_order,
            call_id,
        )
        
        # Trigger processing if this is the last expected packet
        if request.sequence == request.total_packets - 1:
            background_tasks.add_task(
                process_call_async,
                call_id,
            )
        
    except Exception as e:
        logger.error(f"Error ingesting packet for {call_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to ingest packet",
        )
    
    return {"status": "accepted", "call_id": call_id, "sequence": request.sequence}


async def validate_packet_order(call_id: str):
    """
    Validate that packets arrived in order.
    Logs warnings for missing packets (non-blocking).
    """
    from database import async_session
    
    async with async_session() as db:
        try:
            stmt = select(Call).where(Call.id == call_id)
            result = await db.execute(stmt)
            call = result.scalars().first()
            
            if not call:
                return
            
            # Get all packets
            stmt = select(AudioPacket).where(AudioPacket.call_id == call_id)
            result = await db.execute(stmt)
            packets = result.scalars().all()
            
            if not packets:
                return
            
            # Check for missing sequences
            sequences = sorted([p.sequence for p in packets])
            expected = set(range(max(sequences) + 1))
            actual = set(sequences)
            missing = expected - actual
            
            if missing:
                logger.warning(
                    f"Missing packets for call {call_id}: {sorted(missing)}"
                )
                call.missing_packets = json.dumps(sorted(list(missing)))
                await db.commit()
            
        except Exception as e:
            logger.error(f"Error validating packet order for {call_id}: {e}")


async def process_call_async(call_id: str):
    """
    Process call asynchronously:
    1. Concatenate audio packets
    2. Call AI transcription service with retry
    3. Analyze sentiment
    4. Update call status
    """
    from database import async_session
    
    async with async_session() as db:
        try:
            # Get call and packets
            stmt = select(Call).where(Call.id == call_id)
            result = await db.execute(stmt)
            call = result.scalars().first()
            
            if not call:
                logger.error(f"Call not found: {call_id}")
                return
            
            # Update status to processing
            call.status = CallStatus.PROCESSING_AI
            call.started_processing_at = datetime.utcnow()
            await db.commit()
            
            # Get all packets in order
            stmt = (
                select(AudioPacket)
                .where(AudioPacket.call_id == call_id)
                .order_by(AudioPacket.sequence)
            )
            result = await db.execute(stmt)
            packets = result.scalars().all()
            
            if not packets:
                logger.error(f"No packets found for call {call_id}")
                call.status = CallStatus.FAILED
                await db.commit()
                return
            
            # Concatenate audio data
            audio_data = "".join([p.data for p in packets])
            
            # Process with AI service (with retry)
            try:
                transcription, sentiment, confidence = await ai_service.process_with_retry(
                    audio_data
                )
                
                # Update call with results
                call.transcription = transcription
                call.sentiment = sentiment
                call.confidence_score = confidence
                call.status = CallStatus.COMPLETED
                call.completed_at = datetime.utcnow()
                
                if call.started_processing_at:
                    duration = (call.completed_at - call.started_processing_at).total_seconds()
                    call.processing_duration = duration
                
                # Log success
                log = ProcessingLog(
                    id=f"{call_id}-success",
                    call_id=call_id,
                    attempt_number=call.retry_count + 1,
                    status="success",
                    duration_ms=int(call.processing_duration * 1000) if call.processing_duration else 0,
                )
                db.add(log)
                
                logger.info(
                    f"Call {call_id} processed successfully: "
                    f"sentiment={sentiment}, confidence={confidence:.2f}"
                )
                
            except AIServiceError as e:
                logger.error(f"AI processing failed for call {call_id}: {e}")
                call.status = CallStatus.FAILED
                call.completed_at = datetime.utcnow()
                
                # Log failure
                log = ProcessingLog(
                    id=f"{call_id}-failed-{uuid.uuid4()}",
                    call_id=call_id,
                    attempt_number=call.retry_count + 1,
                    status="failed",
                    error_message=str(e),
                )
                db.add(log)
            
            call.retry_count = 0
            call.next_retry_at = None
            await db.commit()
            
        except Exception as e:
            logger.error(f"Unexpected error processing call {call_id}: {e}")


@router.get("/status/{call_id}")
async def get_call_status(
    call_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get the status of a specific call"""
    try:
        stmt = select(Call).where(Call.id == call_id)
        result = await db.execute(stmt)
        call = result.scalars().first()
        
        if not call:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Call {call_id} not found",
            )
        
        return CallResponse.from_orm(call)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching call status: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch call status",
        )


@router.get("/list")
async def list_calls(
    status: Optional[str] = None,
    limit: int = 100,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
):
    """List calls with optional filtering"""
    try:
        stmt = select(Call)
        
        if status:
            stmt = stmt.where(Call.status == CallStatus(status))
        
        stmt = stmt.offset(offset).limit(limit)
        result = await db.execute(stmt)
        calls = result.scalars().all()
        
        return [CallResponse.from_orm(call) for call in calls]
        
    except Exception as e:
        logger.error(f"Error listing calls: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list calls",
        )
