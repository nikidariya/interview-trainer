"""Render architecture.png: python docs/render_architecture.py (requires Pillow)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
image = Image.new("RGB", (1800, 1360), "#f5f7fb")
draw = ImageDraw.Draw(image)


def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(str(ROOT / "app" / "fonts" / name), size)


def text(x, y, value, size=22, bold=False, fill="#23334d"):
    draw.multiline_text((x, y), value, font=font(size, bold), fill=fill, spacing=8)


def box(x, y, w, h, title, body, color="#ffffff"):
    draw.rounded_rectangle((x, y, x + w, y + h), radius=16,
                           fill=color, outline="#a8b8cd", width=2)
    text(x + 20, y + 16, title, 24, True)
    text(x + 20, y + 56, body, 21)


def arrow(points, label=None, label_at=None):
    draw.line(points, fill="#56708f", width=3)
    x, y = points[-1]
    px, py = points[-2]
    if x == px:
        delta = 12 if y > py else -12
        triangle = [(x, y), (x - 6, y - delta), (x + 6, y - delta)]
    else:
        delta = 12 if x > px else -12
        triangle = [(x, y), (x - delta, y - 6), (x - delta, y + 6)]
    draw.polygon(triangle, fill="#56708f")
    if label:
        text(*label_at, label, 19)


text(60, 35, "Тренажёр собеседований · архитектура", 38, True)
text(60, 92, "Оркестратор управляет ходом интервью; четыре роли используют одну модель GigaChat", 24)

box(60, 160, 400, 150, "Пользователь · Streamlit", "Вакансия: текст и/или ссылка\nОтветы и просьбы пояснить\nВход и история интервью", "#e5efff")
box(550, 160, 570, 150, "Подготовка вакансии", "Есть ссылка → чтение страницы\nАналитик проверяет: это вакансия?\nНет пригодного текста → запросить вручную")
box(1220, 160, 520, 150, "Аналитик вакансии", "Текст → должность и уровень\nПлан из пяти тем", "#eee8ff")
arrow([(460, 235), (550, 235)])
arrow([(1120, 235), (1220, 235)])

box(1220, 370, 520, 130, "Интервьюер", "Первый / следующий вопрос\nили уточнение по текущей теме", "#eee8ff")
arrow([(1480, 310), (1480, 370)])
box(550, 370, 570, 130, "Сообщение пользователя", "Интервьюер проверяет тип:\nответ или просьба пояснить вопрос", "#eee8ff")
arrow([(1220, 435), (1120, 435)])
box(60, 370, 400, 180, "Пояснение / переспрос", "Без оценки и смены темы\nЛимит уточнений не тратится\nНераспознанный формат\n→ переспрос пользователя", "#e5efff")
arrow([(550, 430), (460, 430)])
arrow([(260, 550), (260, 585), (835, 585), (835, 500)],
      "новое сообщение", (360, 554))

box(550, 650, 570, 140, "Оценщик", "Четыре критерия по шкале 1–5\nКонкретика · Структура\nРелевантность · Глубина", "#eee8ff")
arrow([(1000, 500), (1000, 650)], "ответ", (1015, 600))
box(550, 855, 570, 155, "Оркестратор · решение по оценке", "Конкретика < 3 и уточнения ещё не было\n→ одно уточнение по той же теме\nИначе → следующая тема", "#fff0d4")
arrow([(835, 790), (835, 855)])
arrow([(1120, 925), (1170, 925), (1170, 535), (1480, 535), (1480, 500)])
text(1220, 555, "Остались темы / нужно уточнение", 20)

box(550, 1090, 570, 140, "Тренер · итоговый разбор", "План + диалог + оценки\nВ интерфейсе — индикатор ожидания\nЧтение разбора и скачивание PDF", "#eee8ff")
arrow([(835, 1010), (835, 1090)], "все пять тем пройдены", (850, 1030))

box(60, 650, 400, 250, "Состояние и хранение", "Streamlit ↔ app.interviews\n↕ PostgreSQL после входа\n\nАккаунты, вакансия, диалог,\nоценки, прогресс и разбор\nГость: только память сессии", "#def3ed")
arrow([(120, 310), (30, 310), (30, 750), (60, 750)])
text(60, 940, "История после входа:\nпродолжить интервью\nили открыть готовый разбор", 22)

box(1220, 690, 520, 220, "Общий клиент GigaChat", "Четыре роли → app.gigachat_client\nМодель по умолчанию: GigaChat-3-Pro\nПромпты · таймауты · повторы\n\nЖурнал: logs/llm_calls.jsonl", "#e5efff")
text(1220, 955, "Обычный проход: 17 вызовов модели\nбез ссылки, уточнений и ошибок.\nЧтение ссылки добавляет проверку\nстраницы аналитиком.", 22)
text(60, 1290, "Источник: app/orchestrator.py · app/ui.py · app/interviews.py · app/agents/", 22)

image.save(Path(__file__).with_name("architecture.png"))
