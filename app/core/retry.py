"""Retry Mechanism — Exponential backoff with checkpoint support."""
import asyncio
import json
import time
from functools import wraps
from pathlib import Path
from typing import Any, Callable, TypeVar

from app.core.logging_config import get_logger

logger = get_logger("retry")

T = TypeVar("T")


class RetryError(Exception):
    """Exception raised when all retry attempts are exhausted."""
    
    def __init__(self, message: str, last_error: Exception | None = None, attempts: int = 0):
        super().__init__(message)
        self.last_error = last_error
        self.attempts = attempts


def retry(
    max_attempts: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
    exponential: bool = True,
    retry_on: tuple[type[Exception], ...] | None = None,
    checkpoint_callback: Callable[[int, Any], None] | None = None,
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    """
    Decorator for retry logic with exponential backoff.
    
    Args:
        max_attempts: Maximum number of retry attempts
        base_delay: Base delay in seconds between retries
        max_delay: Maximum delay cap in seconds
        exponential: Use exponential backoff (True) or constant delay (False)
        retry_on: Tuple of exception types to retry on (default: all exceptions)
        checkpoint_callback: Optional callback to save checkpoints
    """
    
    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @wraps(func)
        async def wrapper(*args, **kwargs) -> T:
            last_error: Exception | None = None
            retry_types = retry_on or (Exception,)
            
            for attempt in range(1, max_attempts + 1):
                try:
                    logger.info(
                        "function_call",
                        function=func.__name__,
                        attempt=attempt,
                        max_attempts=max_attempts,
                    )
                    result = await func(*args, **kwargs)
                    
                    # Save checkpoint if callback provided
                    if checkpoint_callback and attempt > 1:
                        checkpoint_callback(attempt, result)
                    
                    return result
                    
                except retry_types as e:
                    last_error = e
                    
                    if attempt == max_attempts:
                        logger.error(
                            "retry_exhausted",
                            function=func.__name__,
                            attempts=attempt,
                            error=str(e),
                        )
                        raise RetryError(
                            f"Failed after {max_attempts} attempts: {str(e)}",
                            last_error=e,
                            attempts=attempt,
                        )
                    
                    # Calculate delay
                    if exponential:
                        delay = min(base_delay * (2 ** (attempt - 1)), max_delay)
                    else:
                        delay = base_delay
                    
                    # Add jitter (±10%)
                    jitter = delay * 0.1 * (2 * asyncio.get_event_loop().time() % 1 - 1)
                    delay = max(0.1, delay + jitter)
                    
                    logger.warning(
                        "retry_attempt",
                        function=func.__name__,
                        attempt=attempt,
                        max_attempts=max_attempts,
                        delay=delay,
                        error=str(e),
                    )
                    
                    await asyncio.sleep(delay)
                    
                except Exception as e:
                    # Non-retryable exception
                    logger.error(
                        "non_retryable_error",
                        function=func.__name__,
                        error=str(e),
                        error_type=type(e).__name__,
                    )
                    raise
            
            # Should never reach here, but just in case
            raise RetryError(
                f"Failed after {max_attempts} attempts",
                last_error=last_error,
                attempts=max_attempts,
            )
        
        return wrapper
    return decorator


class CheckpointManager:
    """Manage checkpoints for long-running tasks."""
    
    def __init__(self, checkpoint_dir: str):
        self.checkpoint_dir = Path(checkpoint_dir)
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)
        self._logger = get_logger("checkpoint")
    
    def save(self, session_id: str, step: str, data: dict[str, Any]) -> None:
        """Save a checkpoint."""
        checkpoint_file = self.checkpoint_dir / f"{session_id}_{step}.json"
        checkpoint_data = {
            "session_id": session_id,
            "step": step,
            "timestamp": time.time(),
            "data": data,
        }
        
        with open(checkpoint_file, "w", encoding="utf-8") as f:
            json.dump(checkpoint_data, f, ensure_ascii=False, indent=2)
        
        self._logger.info("checkpoint_saved", session_id=session_id, step=step)
    
    def load(self, session_id: str, step: str) -> dict[str, Any] | None:
        """Load a checkpoint."""
        checkpoint_file = self.checkpoint_dir / f"{session_id}_{step}.json"
        
        if not checkpoint_file.exists():
            return None
        
        with open(checkpoint_file, "r", encoding="utf-8") as f:
            checkpoint_data = json.load(f)
        
        self._logger.info("checkpoint_loaded", session_id=session_id, step=step)
        return checkpoint_data.get("data")
    
    def list_checkpoints(self, session_id: str) -> list[str]:
        """List all checkpoints for a session."""
        pattern = f"{session_id}_*.json"
        checkpoints = []
        
        for checkpoint_file in self.checkpoint_dir.glob(pattern):
            step = checkpoint_file.stem.replace(f"{session_id}_", "")
            checkpoints.append(step)
        
        return sorted(checkpoints)
    
    def cleanup(self, session_id: str, keep_last: int = 1) -> None:
        """Clean up old checkpoints, keeping only the last N."""
        checkpoints = self.list_checkpoints(session_id)
        
        if len(checkpoints) <= keep_last:
            return
        
        # Remove old checkpoints
        for step in checkpoints[:-keep_last]:
            checkpoint_file = self.checkpoint_dir / f"{session_id}_{step}.json"
            checkpoint_file.unlink()
            self._logger.info("checkpoint_cleaned", session_id=session_id, step=step)
