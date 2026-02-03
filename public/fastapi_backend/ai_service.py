"""
Mock AI Service with realistic failure and latency simulation
Implements retry strategy with exponential backoff
"""

import asyncio
import random
import logging
import time
from datetime import datetime, timedelta
from typing import Optional

from config import settings
from models import Sentiment

logger = logging.getLogger(__name__)


class AIServiceError(Exception):
    """Base exception for AI service errors"""
    pass


class AIServiceUnavailable(AIServiceError):
    """Service temporarily unavailable - can be retried"""
    pass


class AIServiceInvalid(AIServiceError):
    """Invalid request - should not be retried"""
    pass


class ExponentialBackoffRetry:
    """Exponential backoff retry strategy"""

    def __init__(
        self,
        max_retries: int = settings.MAX_RETRIES,
        initial_backoff: float = settings.INITIAL_BACKOFF,
        max_backoff: float = settings.MAX_BACKOFF,
        multiplier: float = settings.BACKOFF_MULTIPLIER,
    ):
        self.max_retries = max_retries
        self.initial_backoff = initial_backoff
        self.max_backoff = max_backoff
        self.multiplier = multiplier

    def get_wait_time(self, attempt: int) -> float:
        """Calculate wait time for a given attempt"""
        wait_time = self.initial_backoff * (self.multiplier ** attempt)
        return min(wait_time, self.max_backoff)

    def get_next_retry_time(self, attempt: int) -> datetime:
        """Get the next retry timestamp"""
        wait_time = self.get_wait_time(attempt)
        return datetime.utcnow() + timedelta(seconds=wait_time)


class MockAIService:
    """Mock AI transcription and sentiment analysis service"""

    def __init__(self):
        self.failure_rate = settings.AI_SERVICE_FAILURE_RATE
        self.latency_min = settings.AI_SERVICE_LATENCY_MIN
        self.latency_max = settings.AI_SERVICE_LATENCY_MAX
        self.retry_strategy = ExponentialBackoffRetry()

    async def simulate_latency(self):
        """Simulate network latency"""
        latency = random.uniform(self.latency_min, self.latency_max)
        await asyncio.sleep(latency)

    def should_fail(self) -> bool:
        """Randomly determine if the service should fail"""
        return random.random() < self.failure_rate

    async def transcribe(self, audio_data: str, attempt: int = 0) -> str:
        """
        Transcribe audio data
        
        Args:
            audio_data: Base64 encoded audio
            attempt: Retry attempt number
            
        Returns:
            Transcribed text
            
        Raises:
            AIServiceUnavailable: Service temporarily unavailable
            AIServiceInvalid: Invalid request
        """
        logger.info(f"Transcribing audio (attempt {attempt + 1})...")
        
        # Simulate latency
        await self.simulate_latency()
        
        # Simulate failure
        if self.should_fail():
            logger.warning(f"Transcription failed (attempt {attempt + 1})")
            raise AIServiceUnavailable("Service temporarily unavailable (503)")
        
        # Return mock transcription
        mock_transcriptions = [
            "Thank you for calling, how can I assist you today?",
            "I need help with my account information",
            "Can you process my refund request?",
            "What is your business hours?",
            "I am experiencing technical difficulties",
            "Please transfer me to a human agent",
            "I am satisfied with your service",
            "This is unacceptable, I want to speak to a manager",
        ]
        
        return random.choice(mock_transcriptions)

    async def analyze_sentiment(self, text: str, attempt: int = 0) -> tuple[Sentiment, float]:
        """
        Analyze sentiment of transcribed text
        
        Args:
            text: Text to analyze
            attempt: Retry attempt number
            
        Returns:
            Tuple of (sentiment, confidence_score)
            
        Raises:
            AIServiceUnavailable: Service temporarily unavailable
        """
        logger.info(f"Analyzing sentiment (attempt {attempt + 1})...")
        
        # Simulate latency
        await self.simulate_latency()
        
        # Simulate failure
        if self.should_fail():
            logger.warning(f"Sentiment analysis failed (attempt {attempt + 1})")
            raise AIServiceUnavailable("Service temporarily unavailable (503)")
        
        # Mock sentiment analysis
        keywords_positive = ["thank", "great", "excellent", "satisfied", "help"]
        keywords_negative = ["problem", "unacceptable", "manager", "bad", "terrible"]
        
        text_lower = text.lower()
        
        positive_count = sum(1 for kw in keywords_positive if kw in text_lower)
        negative_count = sum(1 for kw in keywords_negative if kw in text_lower)
        
        if positive_count > negative_count:
            sentiment = Sentiment.POSITIVE
            confidence = 0.7 + random.random() * 0.3
        elif negative_count > positive_count:
            sentiment = Sentiment.NEGATIVE
            confidence = 0.65 + random.random() * 0.35
        else:
            sentiment = Sentiment.NEUTRAL
            confidence = 0.5 + random.random() * 0.5
        
        return sentiment, confidence

    async def process_with_retry(
        self,
        audio_data: str,
    ) -> tuple[str, Sentiment, float]:
        """
        Process audio with exponential backoff retry
        
        Returns:
            Tuple of (transcription, sentiment, confidence_score)
            
        Raises:
            AIServiceError: All retries exhausted
        """
        transcription = None
        sentiment = None
        confidence = None
        last_error = None
        
        for attempt in range(self.retry_strategy.max_retries):
            try:
                # Transcribe
                transcription = await self.transcribe(audio_data, attempt)
                
                # Analyze sentiment
                sentiment, confidence = await self.analyze_sentiment(
                    transcription, attempt
                )
                
                logger.info(
                    f"Processing succeeded on attempt {attempt + 1}: "
                    f"sentiment={sentiment}, confidence={confidence:.2f}"
                )
                return transcription, sentiment, confidence
                
            except AIServiceUnavailable as e:
                last_error = e
                logger.warning(
                    f"Attempt {attempt + 1} failed: {e}. "
                    f"Retrying in {self.retry_strategy.get_wait_time(attempt):.1f}s..."
                )
                
                if attempt < self.retry_strategy.max_retries - 1:
                    wait_time = self.retry_strategy.get_wait_time(attempt)
                    await asyncio.sleep(wait_time)
                    
            except AIServiceInvalid as e:
                logger.error(f"Invalid request (not retrying): {e}")
                raise
        
        # All retries exhausted
        logger.error(f"All {self.retry_strategy.max_retries} retries exhausted")
        raise AIServiceError(
            f"Failed after {self.retry_strategy.max_retries} attempts: {last_error}"
        )


# Global instance
ai_service = MockAIService()
