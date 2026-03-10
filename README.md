# Corporate Data Analytics Platform (CDAP) — ЛР2

**Лабораторная работа №2** — Упаковка многокомпонентного аналитического приложения с помощью Docker и Docker Compose.

---

## Информация о студенте

- **ФИО:** _указать_
- **Группа:** _указать_
- **Вариант:** 13

---

## Бизнес-задача

**Категория данных:** Ритейл (Retail)

Прогнозирование спроса на сезонные товары. Модель Prophet в контейнере.

Источник данных: [Online Retail II UCI](https://archive.ics.uci.edu/ml/datasets/Online+Retail+II)

---

## Архитектура

```
┌──────────────┐     ┌──────────────┐     ┌──────────────────┐
│   db         │     │   loader     │     │  analytics_app   │
│  PostgreSQL  │◄────│  ETL-скрипт  │     │  Streamlit +     │
│  16-alpine   │     │  (init)      │     │  Prophet         │
│              │◄────┼──────────────┼─────│                  │
└──────┬───────┘     └──────────────┘     └────────┬─────────┘
       │  pgdata (volume)                          │ :8501
       └───────────────────────────────────────────┘
                   backend-network
```

| Сервис | Описание | Порт |
|--------|----------|------|
| `db` | PostgreSQL 16 (alpine), healthcheck `pg_isready` | 5432 |
| `loader` | Init-контейнер: CSV → БД, завершается | — |
| `analytics_app` | Streamlit + Prophet прогноз | 8501 |

---

## Структура проекта

```
├── data/                      # Сырые данные (bind mount, не в Git)
├── notebooks/                 # Jupyter-ноутбуки
├── src/
│   ├── __init__.py
│   ├── loader.py              # ETL-скрипт (init-контейнер)
│   └── requirements-loader.txt
├── docs/                      # Скриншоты
├── app.py                     # Streamlit-дашборд с Prophet
├── Dockerfile                 # Образ analytics_app
├── Dockerfile.loader          # Образ loader (init)
├── docker-compose.yml         # Оркестрация
├── requirements.txt           # Зависимости app
├── .dockerignore
├── .env.example
├── .gitignore
└── README.md
```

---

## Запуск

```bash
cp .env.example .env
docker-compose up --build
# http://localhost:8501
```

---

## Docker Best Practices

- Базовый образ: `python:3.10-slim` (фиксированная версия)
- Непривилегированный пользователь (UID 1000)
- Объединённые RUN, очистка кэша (`--no-cache-dir`, `rm -rf /var/lib/apt/lists/*`)
- Кэширование слоёв: requirements копируется до кода
- `.dockerignore`: `.venv`, `.git`, `__pycache__`, `*.csv`
- Пароли в `.env`, не захардкожены
- Named volume `pgdata` для БД
- Bind mount `./data:/data:ro` (только чтение)
- Healthcheck PostgreSQL (`pg_isready`)
- Init-контейнер с `condition: service_healthy`
- Изолированная сеть `backend-network`

---

## Скриншоты

Скриншоты (`docker ps`, логи, дашборд) в папке [`docs/`](./docs/).
