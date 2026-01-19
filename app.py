import pandas as pd
import plotly.express as px
import streamlit as st
from data import BulldogJobScraper
from logic import Converter

st.set_page_config(layout="wide", page_title="Oferty IT")
st.title("Analiza Ofert - Bulldogjobs.com")

scraper = BulldogJobScraper()
df = scraper.scrape()

df["srednia"] = (df["minimalne_wynagrodzenie"] + df["maksymalne_wynagrodzenie"]) / 2

df["tryb_pracy"] = df["lokalizacja"].apply(Converter.check_remote)

col1, col2 = st.columns(2)

with col1:
    st.subheader("Średnie zarobki wg doświadczenia")

    avg_exp = Converter.get_avg_salary_by_experience(df)

    fig1 = px.bar(
        avg_exp,
        x="doswiadczenie",
        y="srednia_PLN",
        labels={"srednia_PLN": "Średnie Wynagrodzenie (PLN)", "doswiadczenie": "Doświadczenie"},
        color="srednia_PLN",
        color_continuous_scale="Viridis",
    )
    st.plotly_chart(fig1, width="stretch")

with col2:
    st.subheader("Udział poziomów doświadczenia")
    exp_counts = df["doswiadczenie"].value_counts().reset_index()
    fig2 = px.pie(
        exp_counts,
        names="doswiadczenie",
        values="count",
        hole=0.4,
        color_discrete_sequence=px.colors.qualitative.Pastel,
    )
    st.plotly_chart(fig2, width="stretch")

col3, col4 = st.columns(2)

with col3:
    st.subheader("Ranking miast")
    df_exploded = df.explode("lokalizacja")
    city_ranking = df_exploded[df_exploded["lokalizacja"] != "Remote"]["lokalizacja"].value_counts().reset_index()

    if not city_ranking.empty:
        fig3 = px.bar(
            city_ranking,
            x="count",
            y="lokalizacja",
            orientation="h",
            labels={"count": "Liczba ofert", "lokalizacja": "Miasto"},
            color="count",
            color_continuous_scale="Blues",
        )
        st.plotly_chart(fig3, width="stretch")
    else:
        st.info("Brak ofert z konkretnymi miastami (same oferty zdalne).")

with col4:
    st.subheader("Praca Zdalna vs Biuro")
    remote_counts = df["tryb_pracy"].value_counts().reset_index()
    fig4 = px.bar(
        remote_counts,
        x="tryb_pracy",
        y="count",
        labels={"count": "Liczba ofert", "tryb_pracy": "Tryb Pracy"},
        color="tryb_pracy",
        color_discrete_map={"Zdalna": "#00CC96", "Biuro / Hybryda": "#EF553B"},
    )
    st.plotly_chart(fig4, width="stretch")

with st.expander("Dane"):
    st.write(df)
