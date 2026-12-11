from datetime import datetime, timedelta


def parse_iso_time(iso_str: str) -> datetime:
    """Convertit une chaîne ISO horodatée en objet datetime."""
    return datetime.fromisoformat(iso_str)


def format_duration(seconds: int) -> str:
    """Formate une durée en secondes sous forme lisible (ex: 48 min 20 s ou 1 h 12 min)."""
    seconds = max(0, int(seconds))
    hours, rem = divmod(seconds, 3600)
    minutes, secs = divmod(rem, 60)
    if hours > 0:
        return f"{hours} h {minutes:02d} min"
    if minutes > 0:
        return f"{minutes} min {secs:02d} s"
    return f"{secs} s"


def compute_rest_seconds(previous_iso: str, current_iso: str) -> int:
    """Calcule le temps de pause en secondes entre deux séries horodatées."""
    prev_dt = parse_iso_time(previous_iso)
    curr_dt = parse_iso_time(current_iso)
    return max(0, int((curr_dt - prev_dt).total_seconds()))


def compute_session_duration_seconds(start_iso: str, end_iso: str | None = None) -> int:
    """Calcule la durée totale de la séance en secondes."""
    start_dt = parse_iso_time(start_iso)
    end_dt = parse_iso_time(end_iso) if end_iso else datetime.now()
    return max(0, int((end_dt - start_dt).total_seconds()))


def rest_target_delta(elapsed_seconds: int, target_seconds: int) -> timedelta:
    """Retourne l'écart entre le temps écoulé et une cible de repos (négatif = reste du temps)."""
    return timedelta(seconds=elapsed_seconds - target_seconds)
