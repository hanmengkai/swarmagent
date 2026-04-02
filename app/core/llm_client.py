"""LLM Client — AsyncOpenAI wrapper with streaming + tool_call accumulation."""
import json
from dataclasses import dataclass, field
from typing import AsyncGenerator

from openai import AsyncOpenAI

from app.core.config import AgentConfig


@dataclass
class ChatChunk:
    type: str  # "token" | "tool_call" | "tool_calls_done" | "done"
    content: str = ""
    tool_calls: list[dict] = field(default_factory=list)


class LLMClient:
    def __init__(self, config: AgentConfig):
        self._client = AsyncOpenAI(
            base_url=config.base_url,
            api_key=config.api_key,
        )
        self._model = config.model_id

    async def stream_chat(
        self,
        messages: list[dict],
        tools: list[dict] | None = None,
    ) -> AsyncGenerator[ChatChunk, None]:
        kwargs: dict = {
            "model": self._model,
            "messages": messages,
            "stream": True,
        }
        if tools:
            kwargs["tools"] = tools
            kwargs["tool_choice"] = "auto"

        # Accumulate tool_call deltas (OpenAI streams them in pieces)
        accumulated_tool_calls: dict[int, dict] = {}

        async with await self._client.chat.completions.create(**kwargs) as stream:
            async for chunk in stream:
                choice = chunk.choices[0] if chunk.choices else None
                if choice is None:
                    continue

                delta = choice.delta

                # Text token
                if delta.content:
                    yield ChatChunk(type="token", content=delta.content)

                # Tool call delta accumulation
                if delta.tool_calls:
                    for tc_delta in delta.tool_calls:
                        idx = tc_delta.index
                        if idx not in accumulated_tool_calls:
                            accumulated_tool_calls[idx] = {
                                "id": tc_delta.id or "",
                                "type": "function",
                                "function": {"name": "", "arguments": ""},
                            }
                        tc = accumulated_tool_calls[idx]
                        if tc_delta.id:
                            tc["id"] = tc_delta.id
                        if tc_delta.function:
                            if tc_delta.function.name:
                                tc["function"]["name"] += tc_delta.function.name
                            if tc_delta.function.arguments:
                                tc["function"]["arguments"] += tc_delta.function.arguments

                # End of stream
                if choice.finish_reason == "tool_calls":
                    tool_calls = list(accumulated_tool_calls.values())
                    yield ChatChunk(type="tool_calls_done", tool_calls=tool_calls)
                elif choice.finish_reason == "stop":
                    yield ChatChunk(type="done")

    @staticmethod
    def parse_args(arguments_str: str) -> dict:
        try:
            return json.loads(arguments_str)
        except json.JSONDecodeError:
            return {}
