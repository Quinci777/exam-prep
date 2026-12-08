# Тренажёр к экзамену по базам данных

Лабораторная по агентам и веб-приложению. Один репозиторий закрывает три уровня методички.

| Оценка | Что сдано |
| --- | --- |
| 3 | Агент работает по `AGENTS.md`, подключается к MCP `exam-bank`, skill `exam-coach` |
| 4 | Тот же сервис на Django и PostgreSQL в Docker Compose: код написан агентом, ниже есть что смотреть на ревью |
| 5 | Путь SDD: `specs/spec.md` → `specs/plan.md` → `specs/tasks.md`, плюс кэш Valkey |

Предмет — подготовка к экзамену по базам данных: четыре темы, шестнадцать вопросов с разбором и прогресс студента.

## Запуск

Нужны Docker и Docker Compose.

```bash
docker compose up --build
```

Сайт: <http://localhost:8000>

Проверка связки базы и кэша: <http://localhost:8000/health/>

Тесты:

```bash
docker compose exec web python manage.py test
```

Остановка:

```bash
docker compose down
```

Данные PostgreSQL лежат в volume `pgdata`. Чтобы загрузить банк заново с пустой базой: `docker compose down -v`.

## Демо-вход

Сид создаёт учётки при первом запуске.

- Студент: `student` / `student`
- Админка: <http://localhost:8000/admin/> — `admin` / `admin`

Пароли только для локального отчёта.

## MCP и skill

Сервер банка читает `bank/questions.json` и не требует запущенного Docker.

```bash
py -3 -m pip install -r requirements-mcp.txt
```

Конфигурация Cursor: `.cursor/mcp.json`, сервер `exam-bank`, инструменты `list_topics`, `get_question`, `check_answer`. После установки пакета включите сервер в настройках MCP. Skill лежит в `.cursor/skills/exam-coach/SKILL.md` и подхватывается, когда речь о вопросах банка. Правила агента — в `AGENTS.md`.

## Структура

```
AGENTS.md                  правила агента
specs/                     спецификация, план, задачи
bank/questions.json        общий банк
examprep/                  проект Django
quiz/                      модели, страницы, кэш, сид, тесты
templates/                 шаблоны
static/css/app.css
mcp_server/server.py       MCP
.cursor/mcp.json
.cursor/skills/exam-coach/
docker-compose.yml
Dockerfile
```

## Что смотреть на ревью

- Верный вариант не попадает в HTML практики: в шаблоне только текст варианта и его id.
- Чужой `choice_id` не принимается: вариант ищется вместе с вопросом.
- Попытка не даёт удалить вариант из базы (`PROTECT`).
- Ключи Valkey не содержат флага правильности.
- Сид обновляет формулировки, но не пересобирает варианты, чтобы не снести историю ответов.
- Выход из учётки — POST, не ссылка GET.

## Переменные

Образец — `.env.example`. Compose уже подставляет значения для локального стенда: база `examprep` / `examprep`, Valkey `redis://valkey:6379/0`. Секрет Django в compose учебный, для отчёта его менять не нужно.
