"""Ghi transcript hội thoại ra JSONL — dùng để đánh giá (docs/EVALUATION.md)."""

from __future__ import annotations

import json
import math
import statistics
import time
from pathlib import Path

from .config import PROJECT_ROOT

LOG_DIR = PROJECT_ROOT / "logs"


class TranscriptLogger:
    """Mỗi dòng: {"ts", "session", "role", "text", ...extra}. Không ghi audio, không ghi key."""

    def __init__(self, session_id: str, log_dir: Path = LOG_DIR):
        self.session_id = session_id
        log_dir.mkdir(parents=True, exist_ok=True)
        self.path = log_dir / f"transcript-{session_id}.jsonl"

    def write(self, role: str, text: str | None, **extra: object) -> None:
        if not text:
            return
        record = {
            "ts": round(time.time(), 3),
            "session": self.session_id,
            "role": role,
            "text": text,
            **extra,
        }
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def read_transcript(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def latency_stats(values: list[float]) -> tuple[float, float]:
    """(trung bình, p90). p90 theo nearest-rank nên vẫn đúng khi chỉ có vài lượt."""
    ordered = sorted(values)
    return statistics.fmean(ordered), ordered[math.ceil(0.9 * len(ordered)) - 1]
