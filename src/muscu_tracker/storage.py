from dataclasses import asdict
from datetime import datetime
import json
from pathlib import Path

from .models import ExerciseBlock, SetRecord, WorkoutSession
from .timer import compute_session_duration_seconds, format_duration


def build_session_summary(session: WorkoutSession) -> dict:
    """Calcule les statistiques clés d'une séance de musculation."""
    duration_sec = compute_session_duration_seconds(session.start_time, session.end_time)

    volume_by_muscle: dict[str, float] = {}
    sets_by_muscle: dict[str, int] = {}
    rest_durations: list[int] = []

    for block in session.blocks:
        muscle = block.muscle
        volume_by_muscle[muscle] = volume_by_muscle.get(muscle, 0.0) + block.total_volume_kg
        sets_by_muscle[muscle] = sets_by_muscle.get(muscle, 0) + len(block.sets)
        for s in block.sets:
            if s.rest_seconds is not None and s.rest_seconds >= 0:
                rest_durations.append(s.rest_seconds)

    total_rest_sec = sum(rest_durations)
    avg_rest_sec = round(total_rest_sec / len(rest_durations)) if rest_durations else 0

    return {
        "start_time": session.start_time,
        "end_time": session.end_time,
        "duration_seconds": duration_sec,
        "duration_formatted": format_duration(duration_sec),
        "total_volume_kg": round(session.total_volume_kg, 2),
        "total_sets": sum(sets_by_muscle.values()),
        "total_rest_seconds": total_rest_sec,
        "total_rest_formatted": format_duration(total_rest_sec),
        "avg_rest_seconds": avg_rest_sec,
        "avg_rest_formatted": format_duration(avg_rest_sec),
        "volume_by_muscle": {k: round(v, 2) for k, v in volume_by_muscle.items()},
        "sets_by_muscle": sets_by_muscle,
    }


def save_session_json(session: WorkoutSession, directory: str | Path = "data") -> Path:
    """Enregistre la séance (et son résumé) dans un fichier JSON horodaté."""
    out_dir = Path(directory)
    out_dir.mkdir(parents=True, exist_ok=True)

    stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    file_path = out_dir / f"seance_{stamp}.json"

    payload = {
        "summary": build_session_summary(session),
        "session": asdict(session),
    }
    file_path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return file_path


def load_session_json(file_path: str | Path) -> WorkoutSession:
    """Recharge une séance depuis un fichier JSON sauvegardé."""
    raw = json.loads(Path(file_path).read_text(encoding="utf-8"))
    session_data = raw.get("session", raw)

    blocks: list[ExerciseBlock] = []
    for b in session_data.get("blocks", []):
        sets = [
            SetRecord(
                set_number=s["set_number"],
                reps=s["reps"],
                weight_kg=s["weight_kg"],
                rest_seconds=s.get("rest_seconds"),
                recorded_at=s["recorded_at"],
            )
            for s in b.get("sets", [])
        ]
        blocks.append(
            ExerciseBlock(
                muscle=b["muscle"],
                exercise_name=b["exercise_name"],
                sets=sets,
            )
        )

    return WorkoutSession(
        start_time=session_data["start_time"],
        end_time=session_data.get("end_time"),
        blocks=blocks,
    )
