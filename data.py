import requests
import time
from bs4 import BeautifulSoup
import pandas as pd
import re


def download_page(url):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    }
    try:
        response = requests.get(url=url, headers=headers)
        response.raise_for_status()
        return response.text
    except Exception as e:
        print(f"Błąd pobierania {e}")
        return None


def parse_offers(html):
    soup = BeautifulSoup(html, "html.parser")
    offers_html = soup.find_all("a", class_=re.compile(r"^JobListItem_item__"))
    offers_list = []
    for offer in offers_html:
        title = offer.find("h3").text.strip()

        salary_info = offer.find("div", class_=re.compile(r"^JobListItem_item__salary__")).text.replace(" ", "")
        currency = salary_info[-3:]
        if currency != "PLN":
            continue
        salary = salary_info[:-3]
        if "-" in salary:
            min_salary, max_salary = [float(salary) for salary in salary.split("-")]
        else:
            min_salary = float(salary.replace("Od", "").replace("From", ""))
            max_salary = min_salary

        details_info = offer.find("div", class_=re.compile(r"^JobListItem_item__details__"))

        locations_info = details_info.find_all("div")[0]
        contract_info, experience_info = details_info.find_all("div")[-2:]

        raw_text = locations_info.get_text(separator=",", strip=True)
        locations = [loc.strip() for loc in raw_text.split(",") if loc.strip()]
        locations = locations if len(locations) < 3 else locations[2:]
        contract = contract_info.text.split("/")
        offer_description = {
            "stanowisko": title,
            "minimalne_wynagrodzenie": min_salary,
            "maksymalne_wynagrodzenie": max_salary,
            "waluta": currency,
            "doswiadczenie": experience_info.text,
            "lokalizacja": locations,
            "forma_zatrudnienia": contract,
        }
        offers_list.append(offer_description)
    return offers_list


def get_offers():
    base_url = "https://bulldogjob.pl/companies/jobs/s/withSalary,true/"
    number_of_page = 1
    all_offers = []
    while True:
        url = base_url + f"page,{number_of_page}/"
        page_html = download_page(url)
        page_offers = parse_offers(page_html)
        print(f"Załadowano stronę: {number_of_page}")
        if len(page_offers) == 0:
            break
        all_offers.extend(page_offers)
        number_of_page += 1
        time.sleep(0.7)
    return pd.DataFrame(data=all_offers)


if __name__ == "__main__":
    offers = get_offers()
    print(offers)
