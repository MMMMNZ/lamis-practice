import json
from collections import Counter
from datetime import date
from decimal import Decimal
from pathlib import Path
from urllib.request import urlopen

FEED_URL = "https://lamis.badboyidrisov.workers.dev/practice/feed/42c721f7dc1b97765426639b052fc567/today.json"
REPORTS_DIR = Path(__file__).resolve().parent / "reports"

CATEGORIES = (
    "Вывоз мусора",
    "Канцелярия",
    "Кондиционеры",
    "Мебель",
    "Сантехника",
    "Уборка",
    "Электрика",
)


def normalize(value):
    return value.strip().casefold()


def summarize(feed):
    seen = set()
    counts = Counter()
    completed = 0
    expenses = Decimal(0)

    for request in feed["requests"]:
        request_id = request["id"]
        if request_id in seen:
            continue
        seen.add(request_id)
        status = normalize(request["status"])

        if status == "выполнена":
            completed += 1
        if status == "отменена":
            continue

        counts[normalize(request["category"])] += 1
        if request["cost"] is not None:
            expenses += Decimal(str(request["cost"]))

    names = {normalize(name): name for name in CATEGORIES}
    if counts:
        winner = min(counts, key=lambda name: (-counts[name], name))
        category = names.get(winner, winner.capitalize())
    else:
        category = "Нет"

    report_date = date.fromisoformat(feed["date"]).isoformat()
    return report_date, (
        f"Дата: {report_date}\n"
        f"Всего заявок: {len(seen)}\n"
        f"Выполнено: {completed}\n"
        f"Самая частая категория: {category}\n"
        f"Сумма расходов: {int(expenses)} сум\n"
    )


def main():
    with urlopen(FEED_URL, timeout=30) as response:
        feed = json.load(response, parse_float=Decimal)
    report_date, report = summarize(feed)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    (REPORTS_DIR / f"{report_date}.md").write_text(report, encoding="utf-8")


if __name__ == "__main__":
    main()
