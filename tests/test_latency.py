import asyncio

from pipecat.frames.frames import (
    BotStartedSpeakingFrame,
    UserStartedSpeakingFrame,
    UserStoppedSpeakingFrame,
    VADUserStoppedSpeakingFrame,
)
from pipecat.observers.base_observer import FramePushed
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor

from voice_agent.bot import TurnLatencyObserver, build_latency_observer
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


async def test_turn_observer_pairs_only_first_downstream_audio(tmp_path):
    log = TranscriptLogger("turn", tmp_path)
    observer = TurnLatencyObserver(log)
    source, destination = FrameProcessor(), FrameProcessor()

    async def push(frame, ms, direction=FrameDirection.DOWNSTREAM, first=True):
        await observer.on_push_frame(
            FramePushed(source, destination, frame, direction, ms * 1_000_000, first_push=first)
        )

    await push(BotStartedSpeakingFrame(), 0)  # greeting
    await push(UserStoppedSpeakingFrame(), 100)
    await push(UserStartedSpeakingFrame(), 200)  # cancelled turn
    await push(BotStartedSpeakingFrame(), 300)
    stop = UserStoppedSpeakingFrame()
    await push(stop, 500)
    await push(stop, 510, first=False)
    await push(BotStartedSpeakingFrame(), 600, FrameDirection.UPSTREAM)
    await push(BotStartedSpeakingFrame(), 1750)
    await push(BotStartedSpeakingFrame(), 2000)
    await push(UserStoppedSpeakingFrame(), 3000)
    await push(BotStartedSpeakingFrame(), 3500)

    first, second = read_transcript(log.path)
    assert first["text"] == "turn_to_bot"
    assert first["user_stopped_ns"] == 500_000_000
    assert first["bot_started_ns"] == 1_750_000_000
    assert first["latency_seconds"] == 1.25
    assert second["latency_seconds"] == 0.5


def test_latency_cli_keeps_frame_and_vad_intervals_separate(tmp_path, capsys):
    log = TranscriptLogger("both", tmp_path)
    log.write("metric", "user_to_bot", latency_seconds=2.5)
    log.write("metric", "turn_to_bot", latency_seconds=1.25)
    assert main(["latency", str(log.path)]) == 0
    assert capsys.readouterr().out.splitlines() == [
        "user_to_bot | 1 lượt | trung bình 2.500 s | p90 2.500 s",
        "turn_to_bot | 1 lượt | trung bình 1.250 s | p90 1.250 s",
    ]
