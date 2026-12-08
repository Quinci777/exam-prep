"""MCP-сервер банка вопросов. Запускается Cursor по .cursor/mcp.json."""

import json
from pathlib import Path

from mcp.server.fastmcp import FastMCP

BANK_PATH = Path(__file__).resolve().parents[1] / "bank" / "questions.json"
BANK = json.loads(BANK_PATH.read_text(encoding="utf-8"))

mcp = FastMCP("exam-bank")


def _find(question_id):
    for topic in BANK["topics"]:
        for question in topic["questions"]:
            if question["id"] == question_id:
                return topic, question
    return None, None


@mcp.tool()
def list_topics() -> str:
    """Список тем экзамена: slug, название и число вопросов."""
    lines = []
    for topic in BANK["topics"]:
        lines.append(f"{topic['slug']}: {topic['title']} ({len(topic['questions'])} вопросов) — {topic['summary']}")
    return "\n".join(lines)


@mcp.tool()
def get_question(question_id: str) -> str:
    """Текст вопроса и варианты без правильного ответа. Пример id: rel-01."""
    topic, question = _find(question_id)
    if question is None:
        return f"Вопрос {question_id} не найден. Сначала вызовите list_topics."
    lines = [f"[{topic['title']}] {question['prompt']}"]
    for index, choice in enumerate(question["choices"], start=1):
        lines.append(f"{index}. {choice['text']}")
    return "\n".join(lines)


@mcp.tool()
def check_answer(question_id: str, choice_number: int) -> str:
    """Проверяет номер варианта с 1 и возвращает вердикт с пояснением."""
    _, question = _find(question_id)
    if question is None:
        return f"Вопрос {question_id} не найден."
    if choice_number < 1 or choice_number > len(question["choices"]):
        return "Такого варианта нет. Нумерация с 1."
    choice = question["choices"][choice_number - 1]
    mark = "Верно" if choice["correct"] else "Неверно"
    return f"{mark}. {question['explanation']}"


if __name__ == "__main__":
    mcp.run()
