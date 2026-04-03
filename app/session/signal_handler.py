"""Signal handler — process pause/inject/resume signals during agent execution."""
import asyncio
from pathlib import Path
from app.session.manager import get_session_dir


class SignalHandler:
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.signals_dir = get_session_dir(session_id) / "signals"
        self.signals_dir.mkdir(parents=True, exist_ok=True)

    async def check_pause(self) -> bool:
        """Check if pause signal exists."""
        pause_file = self.signals_dir / "pause"
        return pause_file.exists()

    async def wait_for_resume(self) -> None:
        """Block until pause signal is removed."""
        pause_file = self.signals_dir / "pause"
        while pause_file.exists():
            await asyncio.sleep(0.5)

    async def check_inject_messages(self) -> list[str]:
        """Check for inject-* files and return their contents."""
        messages = []
        for inject_file in sorted(self.signals_dir.glob("inject-*")):
            content = inject_file.read_text(encoding="utf-8")
            messages.append(content)
            inject_file.unlink()  # Delete after reading
        return messages

    async def process_signals(self) -> list[str]:
        """Process all signals: pause, inject, etc."""
        # Check pause first
        if await self.check_pause():
            await self.wait_for_resume()

        # Check inject messages
        return await self.check_inject_messages()


def create_pause_signal(session_id: str) -> None:
    """Create a pause signal file."""
    signals_dir = get_session_dir(session_id) / "signals"
    signals_dir.mkdir(parents=True, exist_ok=True)
    (signals_dir / "pause").touch()


def remove_pause_signal(session_id: str) -> None:
    """Remove pause signal to resume execution."""
    pause_file = get_session_dir(session_id) / "signals" / "pause"
    if pause_file.exists():
        pause_file.unlink()


def inject_message(session_id: str, message: str) -> None:
    """Inject a message into the session."""
    import time
    signals_dir = get_session_dir(session_id) / "signals"
    signals_dir.mkdir(parents=True, exist_ok=True)
    inject_file = signals_dir / f"inject-{int(time.time() * 1000)}.md"
    inject_file.write_text(message, encoding="utf-8")
