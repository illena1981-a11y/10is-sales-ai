def format_daily_report(report_date: str, managers: list[dict]) -> str:
    lines = [f"Отчет отдела продаж 10is за {report_date}", ""]
    if not managers:
        lines.append("Нет достаточных данных для отчета.")
    for manager in managers:
        score = manager.get("score")
        score_text = f"{score}/100" if score is not None else "недостаточно данных"
        lines.extend([
            f"Менеджер: {manager.get('name', 'Не определен')}",
            f"Итоговая оценка: {score_text}",
            f"Покрытие данных: {manager.get('coverage_percent', 0)}%",
            f"Проблемы: {', '.join(manager.get('issues', [])) or 'не выявлены по доступным данным'}",
            "",
        ])
    return "\n".join(lines)
