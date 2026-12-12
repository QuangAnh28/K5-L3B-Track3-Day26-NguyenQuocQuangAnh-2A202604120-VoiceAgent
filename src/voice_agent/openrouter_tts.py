"""PCM streaming from OpenRouter, with the selected model's native voice IDs."""

import re

from openai import APIError
from pipecat.frames.frames import ErrorFrame
from pipecat.services.openai.tts import OpenAITTSService


class OpenRouterTTSService(OpenAITTSService):
    async def run_tts(self, text: str, context_id: str):
        settings = self._settings
        try:
            async with self._client.audio.speech.with_streaming_response.create(
                model=settings.model,
                input=text,
                voice=settings.voice,
                response_format="pcm",
                speed=settings.speed,
                instructions=settings.instructions,
            ) as response:
                content_type = response.headers.get("content-type", "").lower()
                if not content_type.startswith(("audio/pcm", "application/octet-stream")):
                    yield ErrorFrame(error=f"Unexpected OpenRouter audio format: {content_type}")
                    return
                rate = re.search(r"(?:^|;)\s*rate=(\d+)", content_type)
                await self.start_tts_usage_metrics(text)
                async for frame in self._stream_audio_frames_from_iterator(
                    response.iter_bytes(self.chunk_size),
                    in_sample_rate=int(rate[1]) if rate else 24000,
                    context_id=context_id,
                ):
                    yield frame
        except APIError as exc:
            yield ErrorFrame(error=f"OpenRouter TTS: {type(exc).__name__} {exc}")
