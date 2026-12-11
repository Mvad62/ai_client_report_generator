import json
import os
from typing import Any

from openai import OpenAI


FIELDS = (
    "client_name",
    "topic",
    "main_request",
    "mood",
    "next_steps",
)

SYSTEM_PROMPT = """
Ты анализируешь транскрибацию диалога с клиентом.
Верни только валидный JSON без Markdown и пояснений.
Используй ровно такие ключи:
client_name, topic, main_request, mood, next_steps.

Правила:
- Если данные неизвестны, используй понятную нейтральную фразу на русском языке.
- next_steps должен содержать конкретные следующие действия.
- Не выдумывай сведения, которых нет в диалоге.
""".strip()


def _empty_report() -> dict[str, str]:
    return {field: "Не указано" for field in FIELDS}


def _parse_json_response(content: str) -> dict[str, str]:
    text = content.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        lines = lines[1:-1] if len(lines) >= 2 else lines
        text = "\n".join(lines).strip()

    try:
        data: Any = json.loads(text)
    except json.JSONDecodeError as exc:
        raise RuntimeError("ИИ вернул ответ в неверном JSON-формате.") from exc

    if not isinstance(data, dict):
        raise RuntimeError("ИИ вернул JSON с неверной структурой.")

    report = _empty_report()
    for field in FIELDS:
        value = data.get(field)
        if isinstance(value, (str, int, float)):
            report[field] = str(value).strip() or "Не указано"
    return report


def process_dialog_with_ai(text: str) -> dict[str, str]:
    settings = {
        "ANYMODEL_KEY": os.getenv("ANYMODEL_KEY"),
        "ANYMODEL_BASE_URL": os.getenv("ANYMODEL_BASE_URL"),
        "ANYMODEL_MODEL": os.getenv("ANYMODEL_MODEL"),
    }
    missing_settings = [
        name for name, value in settings.items() if not value
    ]
    if missing_settings:
        raise RuntimeError(
            "Не настроены параметры "
            f"{', '.join(missing_settings)}. Укажите их в файле .env."
        )

    client = OpenAI(
        api_key=settings["ANYMODEL_KEY"],
        base_url=settings["ANYMODEL_BASE_URL"],
    )

    try:
        response = client.chat.completions.create(
            model=settings["ANYMODEL_MODEL"],
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Транскрибация диалога:\n{text}"},
            ],
            response_format={"type": "json_object"},
        )
    except Exception as exc:
        raise RuntimeError(f"Не удалось получить ответ от ИИ: {exc}") from exc

    content = response.choices[0].message.content
    if not content:
        raise RuntimeError("ИИ вернул пустой ответ.")
    return _parse_json_response(content)
