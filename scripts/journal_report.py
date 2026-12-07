import json
import statistics
import sys
from datetime import datetime, timedelta

path = sys.argv[1] if len(sys.argv) > 1 else "logs/llm_calls.jsonl"
CHECK_MARK = "Определи, является ли последняя"

rows, broken = [], 0
with open(path, encoding="utf-8") as file:
    for line in file:
        if not line.strip():
            continue
        try:
            d = json.loads(line)
            response = (d.get("response") or "").replace("**", "").casefold()
            rows.append({
                "t": datetime.strptime(d["time"], "%Y-%m-%d %H:%M:%S"),
                "agent": d.get("agent"),
                "sec": float(d.get("seconds") or 0),
                "failed": bool(d.get("error")),
                "is_check": CHECK_MARK in (d.get("system_prompt") or ""),
                "clarify": "тип: уточнение" in response,
            })
        except (ValueError, KeyError):
            broken += 1

load = [r for r in rows if r["agent"] == "loadtest"]
rows = [r for r in rows if r["agent"] != "loadtest"]
if not rows:
    sys.exit("Нет вызовов интервью в журнале")


def label(r):
    return "interviewer (проверка: ответ или пояснение)" if r["is_check"] else r["agent"]


print(f"Файл: {path}")
print(f"Вызовов интервью: {len(rows)}; строк loadtest: {len(load)}; нечитаемых строк: {broken}")
print(f"Период: {rows[0]['t']} - {rows[-1]['t']} (время контейнера)")

print("\n== СКОРОСТЬ (успешные вызовы, секунды; включает ожидание очереди) ==")
groups = {}
for r in rows:
    if not r["failed"]:
        groups.setdefault(label(r), []).append(r["sec"])
groups["ВСЕ"] = [r["sec"] for r in rows if not r["failed"]]
for name, vals in groups.items():
    print(f"{name}: n={len(vals)}, медиана {statistics.median(vals):.1f}, "
          f"среднее {statistics.mean(vals):.1f}, максимум {max(vals):.1f}")
print("Самые долгие 5 вызовов:")
for r in sorted((r for r in rows if not r["failed"]), key=lambda r: -r["sec"])[:5]:
    print(f"  {r['t']}  {label(r)}  {r['sec']:.1f} с")

print("\n== НАДЁЖНОСТЬ ==")
failed = [i for i, r in enumerate(rows) if r["failed"]]
helped = 0
for i in failed:
    for nxt in rows[i + 1:]:
        if (nxt["t"] - rows[i]["t"]).total_seconds() > 120:
            break
        if nxt["agent"] == rows[i]["agent"]:
            helped += not nxt["failed"]
            break
print(f"Неудачных вызовов: {len(failed)} из {len(rows)} ({len(failed) / len(rows) * 100:.1f}%)")
print(f"После неудачи был успешный вызов того же агента за 2 минуты: {helped} (оценка по журналу)")

print("\n== ИНТЕРВЬЮ (делю по вызову аналитика после паузы в других агентах) ==")
sessions, prev = [], None
for r in rows:
    if r["agent"] == "analyst" and prev != "analyst":
        sessions.append([])
    if not sessions:
        sessions.append([])
    sessions[-1].append(r)
    prev = r["agent"]
for n, s in enumerate(sessions, 1):
    start = s[0]["t"] - timedelta(seconds=s[0]["sec"])
    wall = (s[-1]["t"] - start).total_seconds()
    answers = sum(1 for r in s if r["agent"] == "evaluator" and not r["failed"])
    print(f"Интервью {n}: вызовов {len(s)}, ошибок {sum(r['failed'] for r in s)}, "
          f"оценённых ответов {answers}, итоговый разбор: {'да' if any(r['agent'] == 'coach' for r in s) else 'нет'}, "
          f"проверок «пояснение или ответ» {sum(r['is_check'] for r in s)} "
          f"(из них решила «уточнение»: {sum(r['clarify'] for r in s)}), "
          f"время модели {sum(r['sec'] for r in s):.0f} с, от начала до конца {wall / 60:.1f} мин")

if load:
    print("\n== loadtest (синтетические вызовы) ==")
    print(f"вызовов {len(load)}, медиана {statistics.median(r['sec'] for r in load):.1f} с, "
          f"максимум {max(r['sec'] for r in load):.1f} с")
