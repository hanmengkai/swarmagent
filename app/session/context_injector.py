"""Context injector — watch and inject context.md changes into agent execution."""
import asyncio
from pathlib import Path
from app.session.manager import get_session_dir


class ContextInjector:
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.context_file = get_session_dir(session_id) / "context.md"
        self._last_mtime = 0.0

    def has_changed(self) -> bool:
        """Check if context.md has been modified."""
        if not self.context_file.exists():
            return False
        current_mtime = self.context_file.stat().st_mtime
        if current_mtime > self._last_mtime:
            self._last_mtime = current_mtime
            return True
        return False

    def read_context(self) -> str:
        """Read current context content."""
        if self.context_file.exists():
            return self.context_file.read_text(encoding="utf-8")
        return ""

    async def watch(self, callback, interval: float = 1.0) -> None:
        """Watch context.md for changes and trigger callback."""
        while True:
            if self.has_changed():
                content = self.read_context()
                await callback(content)
            await asyncio.sleep(interval)
