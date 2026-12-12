import asyncio

from pipecat.frames.frames import (
    BotStartedSpeakingFrame,
    UserStoppedSpeakingFrame,
    VADUserStoppedSpeakingFrame,
)
from pipecat.observers.base_observer import FramePushed
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor

from voice_agent.bot import build_latency_observer
from voice_agent.cli import main
from voice_agent.transcript import TranscriptLogger, read_transcript


async def test_observer_records_only_first_reply_audio(tmp_path):
    log = TranscriptLogger("test", tmp_path)
    observer = build_latency_observer(log)
    source, destination = FrameProcessor(), FrameProcessor()
    for frame in (
        BotStartedSpeakingFrame(),  # greeting
        VADUserStoppedSpeakingFrame(stop_secs=0.2),
        UserStoppedSpeakingFrame(),
        BotStartedSpeakingFrame(),
        BotStartedSpeakingFrame(),
    ):
        await observer.on_push_frame(
            FramePushed(source, destination, frame, FrameDirection.DOWNSTREAM, timestamp=0)
        )
    await asyncio.sleep(0)  # Pipecat dispatches event handlers as tasks.
    (row,) = read_transcript(log.path)
    assert row["role"] == "metric" and row["text"] == "user_to_bot"
    assert row["latency_seconds"] >= 0.19


def test_latency_cli_handles_old_logs_wildcards_and_overlapping_paths(tmp_path, capsys):
    legacy = TranscriptLogger("old", tmp_path)
    legacy.write("user", "Thử micro")
    assert main(["latency", str(legacy.path)]) == 1
    current = TranscriptLogger("new", tmp_path)
    for n in range(1, 11):
        current.write("metric", "user_to_bot", latency_seconds=n)
    assert main(["latency", str(tmp_path / "*.jsonl"), str(current.path)]) == 0
    assert "10 lượt | trung bình 5.500 s | p90 9.000 s" in capsys.readouterr().out


def test_latency_cli_reports_missing_or_invalid_evidence(tmp_path):
    log = TranscriptLogger("bad", tmp_path)
    assert main(["latency", str(log.path)]) == 1
    log.write("metric", "user_to_bot", latency_seconds=-1)
    assert main(["latency", str(log.path)]) == 1
