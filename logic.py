import pandas as pd  # Importowanie biblioteki Pandas do manipulacji danymi

def get_avg_salary_by_experience(dataframe):
    exp_levels = dataframe["doswiadczenie"].unique()  # Pobranie unikalnych wartości poziomów doświadczenia (np. Junior, Mid)
    results = []  # Inicjalizacja pustej listy na wyniki obliczeń

    for level in exp_levels:  # Iteracja przez każdy poziom doświadczenia z osobna
        subset = dataframe[dataframe["doswiadczenie"] == level]  # Tworzenie podzbioru danych tylko dla danego poziomu
        total_sum = subset["srednia"].sum()  # Sumowanie wszystkich średnich wynagrodzeń w tym podzbiorze
        count = len(subset)  # Sprawdzenie liczby ofert dla danego poziomu
        average = total_sum / count  # Obliczenie średniej arytmetycznej wynagrodzenia

        # Dodanie słownika z wynikami (poziom, średnia zaokrąglona do 2 miejsc, liczba ofert) do listy
        results.append({"doswiadczenie": level, "srednia_PLN": round(average, 2), "liczba_ofert": count})

    # Konwersja listy wyników na DataFrame i posortowanie go rosnąco według zarobków
    return pd.DataFrame(results).sort_values("srednia_PLN")


def check_remote(loc_list):
    if "Remote" in loc_list:  # Sprawdzenie, czy słowo "Remote" znajduje się w liście lokalizacji danej oferty
        return "Zdalna"  # Jeśli tak, zwróć etykietę "Zdalna"
    return "Biuro / Hybryda"  # W przeciwnym razie zwróć etykietę "Biuro / Hybryda"