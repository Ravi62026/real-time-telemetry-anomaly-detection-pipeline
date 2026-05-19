"""
Async event bus for streaming events.
"""

import asyncio
import logging
from typing import Callable, List, Any

from src.common.exceptions import StreamingException

logger = logging.getLogger(__name__)


class EventBus:
    """Async event bus for event-driven architecture."""

    def __init__(self, max_queue_size: int = 1000):
        """Initialize event bus.

        Args:
            max_queue_size: Maximum queue size
        """
        self.queue: asyncio.Queue = asyncio.Queue(maxsize=max_queue_size)
        self.subscribers: dict = {}
        self.is_running = False

    async def publish(self, event_type: str, data: Any) -> None:
        """Publish event to bus.

        Args:
            event_type: Type of event
            data: Event data
        """
        event = {
            "type": event_type,
            "data": data,
        }

        try:
            self.queue.put_nowait(event)
            logger.debug(f"Event published: {event_type}")
        except asyncio.QueueFull:
            logger.warning(f"Event queue full, dropping event: {event_type}")
            raise StreamingException("Event queue full")

    async def subscribe(self, event_type: str, callback: Callable) -> None:
        """Subscribe to event type.

        Args:
            event_type: Type of event to subscribe to
            callback: Async callback function
        """
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []

        self.subscribers[event_type].append(callback)
        logger.debug(f"Subscribed to {event_type}")

    async def process_events(self) -> None:
        """Process events from queue and dispatch to subscribers."""
        self.is_running = True
        logger.info("Event bus processing started")

        try:
            while self.is_running:
                try:
                    # Get event from queue with timeout
                    event = await asyncio.wait_for(self.queue.get(), timeout=1.0)

                    # Dispatch to subscribers
                    event_type = event["type"]
                    if event_type in self.subscribers:
                        for callback in self.subscribers[event_type]:
                            try:
                                await callback(event["data"])
                            except Exception as e:
                                logger.error(f"Callback error for {event_type}: {str(e)}")

                except asyncio.TimeoutError:
                    # No events, continue
                    continue

        except Exception as e:
            logger.error(f"Event bus error: {str(e)}")
            self.is_running = False

    def stop(self) -> None:
        """Stop event bus."""
        self.is_running = False
        logger.info("Event bus stopped")

    def get_queue_size(self) -> int:
        """Get current queue size."""
        return self.queue.qsize()
