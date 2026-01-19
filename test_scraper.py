import unittest
from unittest.mock import MagicMock, patch

from bs4 import BeautifulSoup
from data import BaseScraper, BulldogJobScraper


class TestBulldogJobScraper(unittest.TestCase):

    def setUp(self):
        self.scraper = BulldogJobScraper()

    def test_parse_salary_range(self):
        raw = "10 000 - 20 000 PLN"
        result = self.scraper._parse_salary(raw)
        self.assertEqual(result, (10000.0, 20000.0, "PLN"))

    def test_parse_salary_from(self):
        raw = "Od 8 000 PLN"
        result = self.scraper._parse_salary(raw)
        self.assertEqual(result, (8000.0, 8000.0, "PLN"))

    def test_parse_salary_invalid_currency(self):
        raw = "2 000 EUR"
        result = self.scraper._parse_salary(raw)
        self.assertIsNone(result)

    def test_parse_salary_garbage(self):
        raw = "milion"
        result = self.scraper._parse_salary(raw)
        self.assertIsNone(result)

    def test_extract_offer_data_valid(self):
        html_content = """
        <a class="JobListItem_item__link123">
            <h3>Senior Python Developer</h3>
            <div class="JobListItem_item__salary__abc">20 000 - 30 000 PLN</div>
            <div class="JobListItem_item__details__xyz">
                <div>Warszawa, Kraków, Remote</div>
                <div>InnyDiv</div>
                <div>B2B / UoP</div>
                <div>Senior</div>
            </div>
        </a>
        """
        soup = BeautifulSoup(html_content, "html.parser")
        offer_tag = soup.find("a")

        data = self.scraper._extract_offer_data(offer_tag)

        self.assertIsNotNone(data)
        self.assertEqual(data["stanowisko"], "Senior Python Developer")
        self.assertEqual(data["minimalne_wynagrodzenie"], 20000.0)
        self.assertEqual(data["maksymalne_wynagrodzenie"], 30000.0)
        self.assertEqual(data["doswiadczenie"], "Senior")
        self.assertEqual(data["lokalizacja"], ["Remote"])
        self.assertEqual(data["forma_zatrudnienia"], ["B2B ", " UoP"])

    def test_extract_offer_data_missing_salary(self):
        html_content = """
        <a class="JobListItem_item__link">
            <h3>Java Dev</h3>
            <div class="JobListItem_item__details__xyz">...</div>
        </a>
        """
        soup = BeautifulSoup(html_content, "html.parser")
        offer_tag = soup.find("a")

        data = self.scraper._extract_offer_data(offer_tag)
        self.assertIsNone(data)
