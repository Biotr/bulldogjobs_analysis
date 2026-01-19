import re
import time

import pandas as pd
import requests
from bs4 import BeautifulSoup

HEADER = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
}


class BaseScraper:
    def __init__(self, base_url):
        self.base_url = base_url

    def _download_page(self, url):
        try:
            response = requests.get(url=url)
            response.raise_for_status()
            return response.text
        except Exception as e:
            print(f"Błąd pobierania {url}: {e}")
            return None

    def _get_soup(self, page_number):
        url = f"{self.base_url}page,{page_number}/"
        html = self._download_page(url)
        return BeautifulSoup(html, "html.parser")


class BulldogJobScraper(BaseScraper):
    def __init__(self):
        super().__init__("https://bulldogjob.pl/companies/jobs/s/withSalary,true/")

        self.item_pattern = re.compile(r"^JobListItem_item__")
        self.salary_pattern = re.compile(r"^JobListItem_item__salary__")
        self.details_pattern = re.compile(r"^JobListItem_item__details__")

    def _parse_salary(self, salary_raw):
        salary_clean = salary_raw.replace(" ", "")
        currency = salary_clean[-3:]
        if currency != "PLN":
            return None
        amount_part = salary_clean[:-3]
        try:
            if "-" in amount_part:
                min_s, max_s = [float(s) for s in amount_part.split("-")]
                return min_s, max_s, currency
            else:
                amount = float(amount_part.replace("Od", "").replace("From", ""))
                return amount, amount, currency
        except ValueError:
            return None

    def _extract_offer_data(self, offer_html):
        try:
            title = offer_html.find("h3").text.strip()

            salary_div = offer_html.find("div", class_=self.salary_pattern)
            if not salary_div:
                return None

            salary_data = self._parse_salary(salary_div.text)
            if not salary_data:
                return None

            min_salary, max_salary, currency = salary_data
            details_info = offer_html.find("div", class_=self.details_pattern)
            divs = details_info.find_all("div")
            raw_loc_text = divs[0].get_text(separator=",", strip=True)
            locations = [loc.strip() for loc in raw_loc_text.split(",") if loc.strip()]
            locations = locations if len(locations) < 3 else locations[2:]

            contract = divs[-2].text.split("/")
            experience = divs[-1].text

            return {"stanowisko": title, "minimalne_wynagrodzenie": min_salary, "maksymalne_wynagrodzenie": max_salary, "waluta": currency, "doswiadczenie": experience, "lokalizacja": locations, "forma_zatrudnienia": contract}
        except Exception:
            return None

    def scrape(self):
        page_number = 1
        all_offers = []

        while True:
            soup = self._get_soup(page_number)
            offers_html = soup.find_all("a", class_=self.item_pattern)

            if not offers_html:
                break

            for offer_html in offers_html:
                data = self._extract_offer_data(offer_html)
                if data:
                    all_offers.append(data)

            print(f"Strona {page_number} gotowa.")
            page_number += 1
            time.sleep(0.7)

        return pd.DataFrame(data=all_offers)


if __name__ == "__main__":
    my_scraper: BaseScraper = BulldogJobScraper()

    df = my_scraper.scrape()
    print(df.head())
