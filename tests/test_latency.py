"""Bài nâng cao C: latency ghi vào transcript và lệnh voice-agent latency."""

from __future__ import annotations

import asyncio
import time

from voice_agent.cli import main
from voice_agent.transcript import TranscriptLogger, latency_stats, read_transcript


async def test_observer_writes_latency_from_real_user_silence(tmp_path):
    from pipecat.frames.frames import BotStartedSpeakingFrame, VADUserStoppedSpeakingFrame
    from pipecat.observers.base_observer import FramePushed
    from pipecat.processors.frame_processor import FrameDirection, FrameProcessor

    from voice_agent.bot import track_latency

    log = TranscriptLogger("s1", log_dir=tmp_path)
    observer = track_latency(log)
    proc = FrameProcessor()

    def pushed(frame):
        return FramePushed(
            source=proc,
            destination=proc,
            frame=frame,
            direction=FrameDirection.DOWNSTREAM,
            timestamp=0,
        )

    # VAD xác nhận im lặng sau stop_secs=0.5 → người dùng đã ngừng nói từ 0.5s trước đó.
    vad_stop = VADUserStoppedSpeakingFrame(stop_secs=0.5, timestamp=time.time())
    await observer.on_push_frame(pushed(vad_stop))
    await observer.on_push_frame(pushed(BotStartedSpeakingFrame()))
    await asyncio.sleep(0.05)  # event handler của Pipecat chạy trong task riêng

    rows = read_transcript(log.path)
    assert [r["role"] for r in rows] == ["latency"]
    assert 0.5 <= rows[0]["latency_s"] < 1.0


def test_latency_stats_mean_and_nearest_rank_p90():
    assert latency_stats([float(x) for x in range(1, 11)]) == (5.5, 9.0)
    assert latency_stats([1.2]) == (1.2, 1.2)
    assert latency_stats([2.0, 1.0]) == (1.5, 2.0)


def test_latency_command_reads_only_latency_rows(tmp_path, capsys):
    log = TranscriptLogger("s1", log_dir=tmp_path)
    log.write("user", "faker là ai")
    log.write("latency", "1.00s", latency_s=1.0)
    log.write("assistant", "Faker là tuyển thủ đường giữa của T1.")
    log.write("latency", "2.00s", latency_s=2.0)
    assert main(["latency", str(log.path)]) == 0
    out = capsys.readouterr().out
    assert "2 lượt" in out and "trung bình 1.50s" in out and "p90 2.00s" in out


def test_latency_command_reports_missing_file(tmp_path, capsys):
    assert main(["latency", str(tmp_path / "khong-co.jsonl")]) == 1
    assert "không đọc được" in capsys.readouterr().out
