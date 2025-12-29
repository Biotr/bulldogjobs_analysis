import streamlit as st
import pandas as pd
import plotly.express as px
from data import get_offers
from logic import get_avg_salary_by_experience, check_remote

st.set_page_config(layout="wide", page_title="Oferty IT")  # Konfiguracja strony: szeroki układ i tytuł karty przeglądarki
st.title("Analiza Ofert - Bulldogjobs.com")  # Wyświetlenie głównego tytułu na stronie

df = get_offers()  # Pobranie danych o ofertach pracy - zwraca dataframe

df["srednia"] = (df["minimalne_wynagrodzenie"] + df["maksymalne_wynagrodzenie"]) / 2  # Obliczenie średniej pensji z widełek

df["tryb_pracy"] = df["lokalizacja"].apply(check_remote)  # Określenie trybu pracy (zdalna/stacjonarna) na podstawie lokalizacji - zwraca Dataframe

col1, col2 = st.columns(2)  # Podział układu strony na dwie równe kolumny

with col1:  # Rozpoczęcie sekcji dla pierwszej kolumny
    st.subheader("Średnie zarobki wg doświadczenia")  # Dodanie podtytułu wykresu
    avg_exp = get_avg_salary_by_experience(df)  # Agregacja danych: obliczenie średnich zarobków dla poziomów doświadczenia
    fig1 = px.bar(  # Tworzenie pionowego wykresu słupkowego w Plotly
        avg_exp,
        x="doswiadczenie",
        y="srednia_PLN",
        labels={"srednia_PLN": "Średnie Wynagrodzenie (PLN)", "doswiadczenie": "Doświadczenie"},
        color="srednia_PLN",
        color_continuous_scale="Viridis",
    )
    st.plotly_chart(fig1, width="stretch")  # Wyświetlenie wykresu słupkowego w Streamlit

with col2:  # Rozpoczęcie sekcji dla drugiej kolumny
    st.subheader("Udział poziomów doświadczenia")  # Dodanie podtytułu wykresu
    exp_counts = df["doswiadczenie"].value_counts().reset_index()  # Zliczanie liczby ofert dla każdego poziomu doświadczenia
    fig2 = px.pie(  # Tworzenie wykresu kołowego (typu donut)
        exp_counts,
        names="doswiadczenie",
        values="count",
        hole=0.4,
        color_discrete_sequence=px.colors.qualitative.Pastel,
    )
    st.plotly_chart(fig2, width="stretch")  # Wyświetlenie wykresu kołowego w Streamlit

col3, col4 = st.columns(2)  # Utworzenie kolejnego wiersza z dwiema kolumnami

with col3:  # Rozpoczęcie sekcji dla trzeciej kolumny
    st.subheader("️Ranking miast")  # Dodanie podtytułu rankingu miast
    df_exploded = df.explode("lokalizacja")  # Rozbicie list lokalizacji na osobne wiersze (jeśli oferta dotyczy wielu miast)
    city_ranking = df_exploded[df_exploded["lokalizacja"] != "Remote"]["lokalizacja"].value_counts().reset_index()  # Filtrowanie miast i zliczanie ofert

    if not city_ranking.empty:  # Sprawdzenie, czy są jakiekolwiek oferty z przypisanym miastem
        fig3 = px.bar(  # Tworzenie poziomego wykresu słupkowego
            city_ranking,
            x="count",
            y="lokalizacja",
            orientation="h",
            labels={"count": "Liczba ofert", "lokalizacja": "Miasto"},
            color="count",
            color_continuous_scale="Blues",
        )
        st.plotly_chart(fig3, width="stretch")  # Wyświetlenie rankingu miast
    else:
        st.info("Brak ofert z konkretnymi miastami (same oferty zdalne).")  # Komunikat, gdy nie ma danych o miastach

with col4:  # Rozpoczęcie sekcji dla czwartej kolumny
    st.subheader("Praca Zdalna vs Biuro")  # Dodanie podtytułu porównania trybu pracy
    remote_counts = df["tryb_pracy"].value_counts().reset_index()  # Zliczanie ofert zdalnych i stacjonarnych/hybrydowych
    fig4 = px.bar(  # Tworzenie wykresu porównawczego (Zdalna vs Biuro)
        remote_counts,
        x="tryb_pracy",
        y="count",
        labels={"count": "Liczba ofert", "tryb_pracy": "Tryb Pracy"},
        color="tryb_pracy",
        color_discrete_map={"Zdalna": "#00CC96", "Biuro / Hybryda": "#EF553B"},
    )
    st.plotly_chart(fig4, width="stretch")  # Wyświetlenie wykresu trybu pracy

with st.expander("Dane"):  # Utworzenie rozwijanej sekcji pod wykresami
    st.write(df)  # Wyświetlenie surowych danych w formie interaktywnej tabeli
