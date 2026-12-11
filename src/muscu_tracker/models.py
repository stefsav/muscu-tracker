from dataclasses import dataclass, field
from datetime import datetime


MUSCLE_GROUPS: tuple[str, ...] = (
    "Quadriceps",
    "Ischio-jambiers",
    "Fessiers",
    "Mollets",
    "Pectoraux",
    "Dos",
    "Épaules",
    "Biceps",
    "Triceps",
    "Abdominaux",
)


@dataclass
class SetRecord:
    set_number: int
    reps: int
    weight_kg: float
    rest_seconds: int | None = None
    recorded_at: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))

    @property
    def volume_kg(self) -> float:
        return self.reps * self.weight_kg


@dataclass
class ExerciseBlock:
    muscle: str
    exercise_name: str
    sets: list[SetRecord] = field(default_factory=list)

    @property
    def total_volume_kg(self) -> float:
        return sum(s.volume_kg for s in self.sets)


@dataclass
class WorkoutSession:
    start_time: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))
    end_time: str | None = None
    blocks: list[ExerciseBlock] = field(default_factory=list)

    def close(self) -> None:
        if self.end_time is None:
            self.end_time = datetime.now().isoformat(timespec="seconds")

    @property
    def total_volume_kg(self) -> float:
        return sum(block.total_volume_kg for block in self.blocks)
