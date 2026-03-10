"""
loader.py — ETL-скрипт (init-контейнер).
CSV → PostgreSQL.
"""

import os
import sys
import time
import pandas as pd
from sqlalchemy import create_engine, text

DB_USER = os.getenv("POSTGRES_USER", "cdap_user")
DB_PASS = os.getenv("POSTGRES_PASSWORD", "cdap_secret_2026")
DB_HOST = os.getenv("DB_HOST", "db")
DB_PORT = os.getenv("POSTGRES_PORT", "5432")
DB_NAME = os.getenv("POSTGRES_DB", "cdap_retail")

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
DATA_PATH = os.getenv("DATA_PATH", "/data/sales_sample.csv")


def wait_for_db(retries=10, delay=3):
    engine = create_engine(DATABASE_URL)
    for attempt in range(1, retries + 1):
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            print(f"БД доступна (попытка {attempt})")
            return engine
        except Exception as e:
            print(f"Попытка {attempt}/{retries}: БД не готова — {e}")
            time.sleep(delay)
    print("Не удалось подключиться к БД")
    sys.exit(1)


def create_table(engine):
    with engine.connect() as conn:
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS sales (
                id SERIAL PRIMARY KEY,
                invoice_no VARCHAR(20),
                stock_code VARCHAR(20),
                description TEXT,
                quantity INTEGER,
                invoice_date TIMESTAMP,
                unit_price NUMERIC(10, 2),
                total_amount NUMERIC(12, 2),
                customer_id VARCHAR(20),
                country VARCHAR(50)
            )
        """))
        conn.commit()
    print("Таблица sales создана")


def load_csv(engine, filepath):
    if not os.path.exists(filepath):
        print(f"Файл не найден: {filepath}, генерируем тестовые данные")
        generate_sample_data(filepath)
    df = pd.read_csv(filepath)
    df.to_sql("sales", engine, if_exists="replace", index=False)
    print(f"Загружено {len(df)} записей из {filepath}")


def generate_sample_data(filepath):
    import numpy as np
    np.random.seed(42)
    dates = pd.date_range("2024-01-01", periods=365, freq="D")
    n = len(dates)
    df = pd.DataFrame({
        "invoice_no": [f"INV{i:05d}" for i in range(n)],
        "stock_code": [f"SKU{np.random.randint(100, 999)}" for _ in range(n)],
        "description": ["Seasonal Product"] * n,
        "quantity": np.random.randint(1, 50, n),
        "invoice_date": dates,
        "unit_price": np.round(np.random.uniform(5, 100, n), 2),
        "total_amount": np.round(
            np.random.uniform(5, 100, n) * np.random.randint(1, 50, n)
            + 30 * np.sin(np.arange(n) * 2 * np.pi / 365), 2
        ),
        "customer_id": [f"C{np.random.randint(1000, 9999)}" for _ in range(n)],
        "country": ["United Kingdom"] * n,
    })
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    df.to_csv(filepath, index=False)
    print(f"Сгенерировано {n} записей -> {filepath}")


if __name__ == "__main__":
    print("=== CDAP Loader: запуск ETL ===")
    engine = wait_for_db()
    create_table(engine)
    load_csv(engine, DATA_PATH)
    print("=== ETL завершён ===")
