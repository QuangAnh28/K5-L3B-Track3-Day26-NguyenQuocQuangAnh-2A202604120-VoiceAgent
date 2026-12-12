import httpx
import pytest
from pipecat.frames.frames import TTSAudioRawFrame

from voice_agent.config import OPENROUTER_URL, ConfigError, load_config
from voice_agent.openrouter_tts import OpenRouterTTSService


def test_openrouter_requires_its_own_key(base_env):
    with pytest.raises(ConfigError, match="OPENROUTER_API_KEY"):
        load_config({**base_env, "TTS_PROVIDER": "openrouter"}).validate()


async def test_model_voice_and_pcm_rate_survive_openrouter_adapter():
    import json

    def speech(request):
        assert str(request.url) == OPENROUTER_URL + "/audio/speech"
        payload = json.loads(request.content)
        assert payload["voice"] == "Zephyr" and payload["response_format"] == "pcm"
        return httpx.Response(
            200, headers={"Content-Type": "audio/pcm;rate=16000;channels=1"}, content=bytes(640)
        )

    async with httpx.AsyncClient(transport=httpx.MockTransport(speech)) as client:
        service = OpenRouterTTSService(
            api_key="test",
            base_url=OPENROUTER_URL,
            http_client=client,
            sample_rate=24000,
            settings=OpenRouterTTSService.Settings(
                model="google/gemini-2.5-flash-tts", voice="Zephyr"
            ),
        )
        # Pipeline setup() normally sets this; without it chunk_size is 0 and no audio is read.
        service._sample_rate = 24000
        frames = [frame async for frame in service.run_tts("Chào bạn", "turn-1")]
    assert frames and all(isinstance(f, TTSAudioRawFrame) for f in frames)
    assert all(f.sample_rate == 16000 and f.context_id == "turn-1" for f in frames)
    assert sum(len(f.audio) for f in frames) == 640
