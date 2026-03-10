"""
app.py — Streamlit-дашборд: прогноз сезонного спроса (Prophet).
"""

import os
import streamlit as st
import pandas as pd
from sqlalchemy import create_engine

DB_USER = os.getenv("POSTGRES_USER", "cdap_user")
DB_PASS = os.getenv("POSTGRES_PASSWORD", "cdap_secret_2026")
DB_HOST = os.getenv("DB_HOST", "db")
DB_PORT = os.getenv("POSTGRES_PORT", "5432")
DB_NAME = os.getenv("POSTGRES_DB", "cdap_retail")

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"


@st.cache_data
def load_data():
    engine = create_engine(DATABASE_URL)
    query = "SELECT invoice_date, total_amount FROM sales ORDER BY invoice_date"
    df = pd.read_sql(query, engine)
    df["invoice_date"] = pd.to_datetime(df["invoice_date"])
    return df


def make_forecast(df, periods=90):
    from prophet import Prophet
    prophet_df = df.rename(columns={"invoice_date": "ds", "total_amount": "y"})
    prophet_df = prophet_df.groupby("ds")["y"].sum().reset_index()
    model = Prophet(yearly_seasonality=True, weekly_seasonality=True)
    model.fit(prophet_df)
    future = model.make_future_dataframe(periods=periods)
    forecast = model.predict(future)
    return model, forecast


def main():
    st.set_page_config(page_title="CDAP Retail — Прогноз спроса", layout="wide")
    st.title("CDAP — Прогнозирование сезонного спроса")
    st.markdown("**Вариант 13** | Ритейл | Модель Prophet")

    try:
        df = load_data()
        st.subheader("Данные из БД")
        st.dataframe(df.head(20))

        st.subheader("Прогноз спроса (Prophet)")
        periods = st.slider("Горизонт прогноза (дней)", 30, 365, 90)
        model, forecast = make_forecast(df, periods)

        st.line_chart(
            forecast.set_index("ds")[["yhat", "yhat_lower", "yhat_upper"]].tail(periods)
        )

        st.subheader("Компоненты модели")
        fig = model.plot_components(forecast)
        st.pyplot(fig)

    except Exception as e:
        st.error(f"Ошибка подключения к БД: {e}")
        st.info("Убедитесь, что сервисы запущены через docker-compose up")


if __name__ == "__main__":
    main()
