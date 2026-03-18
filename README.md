# 🔍 Персональный AI-анализатор конкурентов

Проект для домашнего задания: анализ конкурентов по **текстам**, **скриншотам/изображениям** и **парсингу сайтов** (Selenium) с сохранением истории.

## ✨ Что сделано по шагам ДЗ

- **Шаг 1**: файлы конкурентов кладём в `data/` (скриншоты/пдф/изображения).
- **Ниша/конкуренты (пример)**:
  - **Радислав Гандапас** — `https://radislavgandapas.com`
  - **Дмитрий Сёмин** — `https://dmitriysemin.ru`
- **Шаг 2**: FastAPI API + запуск через `uvicorn`.
- **Шаг 3**: в JSON-ответы добавлены поля **`design_score` (0–10)** и **`animation_potential` (0–10)**.
- **Шаг 4**: `Selenium` парсит сайт по URL, затем отправляет извлечённый контент на AI-анализ. Есть режим **`auto`** — берёт список конкурентов из `backend/config.py`.
- **Шаг 5**: сборка `competitionmonitor.exe` через `build.py` (PyInstaller).

## 🚀 Запуск

### 1) Установка зависимостей

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 2) Переменные окружения

Файл `.env` **уже существует локально** (не коммитить). Для примера есть `EnvExample.txt`.

Минимально нужно одно из:
- `PROXY_API_KEY` (если используешь proxy gateway)
- или `OPENAI_API_KEY`

### 3) Запуск API

```bash
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

Открой `http://localhost:8000/` или Swagger `http://localhost:8000/docs`.

## 🔌 Эндпоинты (есть алиасы под формулировки ДЗ)

- `POST /analyzetext` (алиас `/analyze_text`)
- `POST /analyzeimage` (алиас `/analyze_image`) — multipart `file`
- `POST /parsedemo` (алиас `/parse_demo`) — `{ "url": "example.com" }` или `{ "url": "auto" }`
- `GET /history`, `DELETE /history`

## 🧩 Сборка exe

```bash
python build.py
```

Готовый файл будет в `dist/competitionmonitor.exe`.

