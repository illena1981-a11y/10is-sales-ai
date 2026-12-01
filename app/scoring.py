"""Предварительная модель; недоступные данные не превращаются в ноль."""
WEIGHTS = {"sales_results": 30, "crm_hygiene": 25, "correspondence": 35, "regulation": 10}


def weighted_score(parts: dict[str, float | None]) -> dict:
    earned = 0.0
    available_weight = 0
    for key, weight in WEIGHTS.items():
        value = parts.get(key)
        if value is None:
            continue
        if not 0 <= value <= 100:
            raise ValueError(f"Оценка {key} должна быть от 0 до 100")
        earned += value * weight / 100
        available_weight += weight
    if not available_weight:
        return {"score": None, "coverage_percent": 0}
    return {"score": round(earned * 100 / available_weight, 1),
            "coverage_percent": round(available_weight, 1)}
