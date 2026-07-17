"""Signal handler — process pause/inject/resume/approval signals during agent execution."""
import asyncio
import time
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

    async def request_approval(
        self,
        gate_id: str,
        description: str,
        timeout_seconds: int = 600,
        required: bool = True,
    ) -> bool:
        """
        Request user approval for a high-risk operation.

        Creates an approval-request file and waits for approve/deny signal.
        Required gates fail closed on timeout; optional gates may auto-approve.
        """
        ts = int(time.time() * 1000)
        request_file = self.signals_dir / f"approval-request-{gate_id}-{ts}.txt"
        approve_file = self.signals_dir / f"approval-approve-{gate_id}"
        deny_file = self.signals_dir / f"approval-deny-{gate_id}"

        # Write the request so external clients can display it
        request_file.write_text(
            f"gate_id={gate_id}\ntimestamp={ts}\ndescription={description}\n",
            encoding="utf-8",
        )

        elapsed = 0.0
        while elapsed < timeout_seconds:
            if deny_file.exists():
                deny_file.unlink()
                request_file.unlink(missing_ok=True)
                return False
            if approve_file.exists():
                approve_file.unlink()
                request_file.unlink(missing_ok=True)
                return True
            await asyncio.sleep(1.0)
            elapsed += 1.0

        # Required safety gates must never become approved merely due to silence.
        request_file.unlink(missing_ok=True)
        return not required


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
