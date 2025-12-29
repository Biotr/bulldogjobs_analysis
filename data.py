import requests
import time
from bs4 import BeautifulSoup
import pandas as pd
import re

#Funkcja pobierająca stonę html i zwraca całego htmla
def download_page(url):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    }
    try:                                                        #Try pozwala na przejmowanie errorów                                           
        response = requests.get(url=url, headers=headers)       #Serwer zwraca odpowiedź na dany request, może pojawić się error ze względu na wadliwy url
        response.raise_for_status()                             #Pojawia się error ze względu na Error code inny niż 200 
        return response.text                                    #Zwracamy całego html'a strony
    except Exception as e:
        print(f"Błąd pobierania {e}")
        return None


def parse_offers(html):
    soup = BeautifulSoup(html, "html.parser")  # Inicjalizacja parsera BeautifulSoup do przetworzenia surowego kodu HTML
    offers_html = soup.find_all("a", class_=re.compile(r"^JobListItem_item__"))  # Znalezienie wszystkich linków (ofert) o klasie zaczynającej się od konkretnego wzorca
    offers_list = []  # Utworzenie pustej listy, w której będą przechowywane gotowe słowniki z danymi ofert
    for offer in offers_html:  # Rozpoczęcie pętli przechodzącej przez każdą znalezioną ofertę
        title = offer.find("h3").text.strip()  # Pobranie tekstu nagłówka h3 (tytuł stanowiska) i usunięcie zbędnych spacji

        salary_info = offer.find("div", class_=re.compile(r"^JobListItem_item__salary__")).text.replace(" ", "")  # Pobranie tekstu o płacy i usunięcie z niego spacji
        currency = salary_info[-3:]  # Wycięcie trzech ostatnich znaków, aby uzyskać kod waluty (np. PLN)
        if currency != "PLN":  # Sprawdzenie, czy waluta to PLN
            continue  # Jeśli waluta jest inna (np. EUR, USD), pomiń tę ofertę i przejdź do następnej
        salary = salary_info[:-3]  # Pobranie części tekstowej płacy bez kodu waluty
        if "-" in salary:  # Sprawdzenie, czy płaca jest podana jako zakres (np. 10000-15000)
            min_salary, max_salary = [float(salary) for salary in salary.split("-")]  # Rozbicie zakresu na dwie liczby typu float
        else:  # Obsługa przypadku, gdy podana jest tylko jedna kwota (np. "Od 10000")
            min_salary = float(salary.replace("Od", "").replace("From", ""))  # Usunięcie słowa "Od"/"From" i konwersja na liczbę
            max_salary = min_salary  # W przypadku braku górnej granicy, przyjmij minimum jako maksimum

        details_info = offer.find("div", class_=re.compile(r"^JobListItem_item__details__"))  # Znalezienie sekcji zawierającej detale (miasto, umowa, doświadczenie)

        locations_info = details_info.find_all("div")[0]  # Pobranie pierwszego elementu div, który zazwyczaj zawiera lokalizacje
        contract_info, experience_info = details_info.find_all("div")[-2:]  # Pobranie dwóch ostatnich elementów div (rodzaj umowy i doświadczenie)

        raw_text = locations_info.get_text(separator=",", strip=True)  # Pobranie tekstu lokalizacji, rozdzielając elementy przecinkiem
        locations = [loc.strip() for loc in raw_text.split(",") if loc.strip()]  # Stworzenie listy miast poprzez podział tekstu i usunięcie pustych elementów
        locations = locations if len(locations) < 3 else locations[2:]  # Specyficzne oczyszczanie listy lokalizacji (pominięcie ikon/dodatkowych etykiet)
        contract = contract_info.text.split("/")  # Podział tekstu o formie zatrudnienia (np. B2B / Umowa o pracę) na listę
        offer_description = {  # Przygotowanie słownika z ustrukturyzowanymi danymi o pojedynczej ofercie
            "stanowisko": title,
            "minimalne_wynagrodzenie": min_salary,
            "maksymalne_wynagrodzenie": max_salary,
            "waluta": currency,
            "doswiadczenie": experience_info.text,
            "lokalizacja": locations,
            "forma_zatrudnienia": contract,
        }
        offers_list.append(offer_description)  # Dodanie gotowego słownika do listy wynikowej
    return offers_list  # Zwrócenie pełnej listy sparsowanych ofert


#Funkcja główna która wykorzystuje powyższe
def get_offers():
    base_url = "https://bulldogjob.pl/companies/jobs/s/withSalary,true/" #Bazowy url do którego doklejamy strony które będziemy scrapować
    number_of_page = 1 # Strona zaczynamy od 1 później iterujemy
    all_offers = [] # Tutaj umieszczamy wszystkie oferty które zostaną zescrapowane ze wszystkich stron
    while True: # Rozpoczynamy pętle
        url = base_url + f"page,{number_of_page}/"     #Doklejamy stronę
        page_html = download_page(url)                 #Uruchamiamy funkcje która zwraca zescrapowanego jednego htmla
        page_offers = parse_offers(page_html)          #Parsujemy tego htmla i dostajemy wszystkie oferty jednej strony
        print(f"Załadowano stronę: {number_of_page}")  
        if len(page_offers) == 0:                      #Jeśli nie ma tam ofert to znaczy że jest to ostatnia strona i przerywamy pętle
            break 
        all_offers.extend(page_offers)                 #Dołączamy oferty jednej strony do reszty
        number_of_page += 1                            #Inkrementujemy strone
        time.sleep(0.7)                                #Czekamy żeby nie zostać zablokowanym przez strone
    return pd.DataFrame(data=all_offers)               #Zwracamy DataFrame ze wszystkimi ofertami


if __name__ == "__main__":
    offers = get_offers()
    print(offers)
