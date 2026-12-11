import time

from .models import MUSCLE_GROUPS, ExerciseBlock, SetRecord, WorkoutSession
from .storage import build_session_summary, save_session_json
from .timer import compute_rest_seconds, format_duration


def prompt_muscle() -> str:
    """Demande à l'utilisateur de choisir un groupe musculaire."""
    print("\nGroupes musculaires :")
    for idx, muscle in enumerate(MUSCLE_GROUPS, start=1):
        print(f"  {idx}. {muscle}")

    while True:
        choice = input("Muscle ciblé (numéro) : ").strip()
        if choice.isdigit():
            index = int(choice) - 1
            if 0 <= index < len(MUSCLE_GROUPS):
                return MUSCLE_GROUPS[index]
        print("Numéro invalide, réessaie.")


def run_rest_countdown(seconds: int) -> None:
    """Lance un minuteur de pause simple en console (interruptible avec Ctrl+C)."""
    if seconds <= 0:
        return
    print(f"Pause cible : {format_duration(seconds)} (Ctrl+C pour passer)")
    try:
        for remaining in range(seconds, 0, -1):
            mins, secs = divmod(remaining, 60)
            print(f"\rRepos restant : {mins:02d}:{secs:02d}  ", end="", flush=True)
            time.sleep(1)
        print("\rRepos terminé ! C'est reparti.          ")
    except KeyboardInterrupt:
        print("\nPause interrompue, reprise immédiate.")


def record_exercise_block() -> ExerciseBlock:
    """Enregistre un bloc d'exercice (muscle + nom + séries/reps/poids/pauses)."""
    muscle = prompt_muscle()
    exercise_name = input("Nom de l'exercice : ").strip() or "Exercice libre"

    target_rest_raw = input("Temps de pause cible en secondes (Entrée pour aucun chrono) : ").strip()
    target_rest = int(target_rest_raw) if target_rest_raw.isdigit() else None

    block = ExerciseBlock(muscle=muscle, exercise_name=exercise_name)
    set_number = 1
    previous_recorded_at: str | None = None

    while True:
        raw = input(
            f"Série {set_number} — <reps> <poids_kg> (ex: 12 60) ou 'fin' : "
        ).strip()

        if raw.lower() == "fin":
            break

        parts = raw.replace(",", ".").split()
        if len(parts) != 2:
            print("Format attendu : <reps> <poids_kg>, par exemple '10 50'.")
            continue

        try:
            reps = int(parts[0])
            weight_kg = float(parts[1])
            if reps <= 0 or weight_kg < 0:
                raise ValueError
        except ValueError:
            print("Valeurs invalides : saisis un nombre de répétitions > 0 et un poids >= 0.")
            continue

        record = SetRecord(set_number=set_number, reps=reps, weight_kg=weight_kg)
        if previous_recorded_at is not None:
            record.rest_seconds = compute_rest_seconds(previous_recorded_at, record.recorded_at)
            print(f"Temps de pause mesuré : {format_duration(record.rest_seconds)}")

        block.sets.append(record)
        previous_recorded_at = record.recorded_at
        set_number += 1

        if target_rest:
            run_rest_countdown(target_rest)

    return block


def run_workout_cli() -> None:
    """Exécute une séance complète de musculation de l'heure de début à l'heure de fin."""
    session = WorkoutSession()
    print("=== Nouvelle séance de musculation ===")
    print(f"Heure de début : {session.start_time}")

    while True:
        block = record_exercise_block()
        if block.sets:
            session.blocks.append(block)
        else:
            print("Aucune série enregistrée sur cet exercice, bloc ignoré.")

        another = input("\nAjouter un autre exercice ? (o/n) : ").strip().lower()
        if another != "o":
            break

    session.close()
    summary = build_session_summary(session)
    saved_path = save_session_json(session)

    print("\n=== Résumé de la séance ===")
    print(f"Début : {summary['start_time']}")
    print(f"Fin   : {summary['end_time']}")
    print(f"Durée : {summary['duration_formatted']}")
    print(f"Séries totales : {summary['total_sets']} | Volume total : {summary['total_volume_kg']} kg")
    print(
        f"Temps de pause total : {summary['total_rest_formatted']} "
        f"(moyenne : {summary['avg_rest_formatted']})"
    )
    if summary["volume_by_muscle"]:
        print("Volume par muscle :")
        for muscle, vol in summary["volume_by_muscle"].items():
            sets_count = summary["sets_by_muscle"][muscle]
            print(f"  - {muscle} : {vol} kg ({sets_count} séries)")

    print(f"\nSéance sauvegardée dans : {saved_path}")
