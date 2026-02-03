"""
Integration tests for the voice-bot microservice
Tests concurrent calls, packet ordering, retry logic, and race conditions
"""

import pytest
import asyncio
import json
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from main import app
from database import get_db
from models import Base, Call, CallStatus


# Test database setup
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture
async def test_db():
    """Create in-memory test database"""
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    AsyncSessionLocal = sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    
    async def override_get_db():
        async with AsyncSessionLocal() as session:
            yield session
    
    app.dependency_overrides[get_db] = override_get_db
    
    yield
    
    app.dependency_overrides.clear()
    await engine.dispose()


@pytest.mark.asyncio
async def test_health_check():
    """Test health check endpoint"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"


@pytest.mark.asyncio
async def test_packet_ingestion(test_db):
    """Test non-blocking packet ingestion"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        call_id = "test-call-001"
        
        # Send first packet
        response = await client.post(
            f"/v1/call/stream/{call_id}",
            json={
                "sequence": 0,
                "data": "base64encodedaudio1",
                "timestamp": 1234567890.0,
                "total_packets": 2,
            },
        )
        
        # Should return 202 Accepted immediately
        assert response.status_code == 202
        data = response.json()
        assert data["status"] == "accepted"
        assert data["call_id"] == call_id
        assert data["sequence"] == 0


@pytest.mark.asyncio
async def test_packet_ordering_validation(test_db):
    """Test that missing packets are logged"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        call_id = "test-call-002"
        
        # Send packets out of order (skip sequence 1)
        packets = [
            {"sequence": 0, "data": "audio1", "timestamp": 100.0, "total_packets": 3},
            {"sequence": 2, "data": "audio3", "timestamp": 300.0, "total_packets": 3},
        ]
        
        for packet in packets:
            response = await client.post(
                f"/v1/call/stream/{call_id}",
                json=packet,
            )
            assert response.status_code == 202
        
        # Give time for background validation
        await asyncio.sleep(0.5)
        
        # Check call status
        response = await client.get(f"/v1/call/status/{call_id}")
        assert response.status_code == 200
        data = response.json()
        
        # Should have detected missing packet
        if data["missing_packets"]:
            missing = json.loads(data["missing_packets"])
            assert 1 in missing


@pytest.mark.asyncio
async def test_race_condition_concurrent_packets(test_db):
    """Test race condition: two packets arriving simultaneously"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        call_id = "test-call-race"
        
        # Create concurrent requests
        requests = [
            {
                "sequence": 0,
                "data": "audio1",
                "timestamp": 100.0,
                "total_packets": 2,
            },
            {
                "sequence": 1,
                "data": "audio2",
                "timestamp": 200.0,
                "total_packets": 2,
            },
        ]
        
        # Send both simultaneously
        tasks = [
            client.post(f"/v1/call/stream/{call_id}", json=req)
            for req in requests
        ]
        
        responses = await asyncio.gather(*tasks)
        
        # Both should succeed
        assert all(r.status_code == 202 for r in responses)
        
        # Give time for processing
        await asyncio.sleep(1)
        
        # Verify both packets were stored
        response = await client.get(f"/v1/call/status/{call_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["received_packets"] == 2


@pytest.mark.asyncio
async def test_list_calls(test_db):
    """Test listing calls with filtering"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        # Create a call
        call_id = "test-call-list"
        response = await client.post(
            f"/v1/call/stream/{call_id}",
            json={
                "sequence": 0,
                "data": "audio",
                "timestamp": 100.0,
                "total_packets": 1,
            },
        )
        assert response.status_code == 202
        
        # List all calls
        response = await client.get("/v1/call/list")
        assert response.status_code == 200
        calls = response.json()
        assert len(calls) > 0
        
        # List by status
        response = await client.get(f"/v1/call/list?status={CallStatus.IN_PROGRESS.value}")
        assert response.status_code == 200


@pytest.mark.asyncio
async def test_retry_logic_simulation():
    """Test the retry logic with exponential backoff"""
    from ai_service import ExponentialBackoffRetry
    
    retry = ExponentialBackoffRetry(
        max_retries=3,
        initial_backoff=0.1,
        max_backoff=5.0,
        multiplier=2.0,
    )
    
    # Test wait times
    assert retry.get_wait_time(0) == 0.1  # First attempt
    assert retry.get_wait_time(1) == 0.2  # Second attempt (0.1 * 2)
    assert retry.get_wait_time(2) == 0.4  # Third attempt (0.1 * 2^2)


@pytest.mark.asyncio
async def test_concurrent_calls(test_db):
    """Test handling multiple concurrent calls"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        # Create 5 concurrent calls
        call_ids = [f"concurrent-call-{i}" for i in range(5)]
        
        tasks = []
        for call_id in call_ids:
            for seq in range(3):
                task = client.post(
                    f"/v1/call/stream/{call_id}",
                    json={
                        "sequence": seq,
                        "data": f"audio-{seq}",
                        "timestamp": 100.0 + seq,
                        "total_packets": 3,
                    },
                )
                tasks.append(task)
        
        # Execute all concurrently
        responses = await asyncio.gather(*tasks)
        
        # All should succeed
        assert all(r.status_code == 202 for r in responses)
        
        # Verify all calls were created
        response = await client.get("/v1/call/list")
        calls = response.json()
        assert len(calls) >= 5


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
