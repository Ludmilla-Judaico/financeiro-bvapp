import unittest

from selenium import webdriver
from selenium.webdriver.chrome.options import Options


class SeleniumTestCase(unittest.TestCase):

    def setUp(self):
        options = Options()
        options.add_argument("--headless=new")

        self.browser = webdriver.Chrome(options=options)
        self.base_url = "http://127.0.0.1:8000"

    def tearDown(self):
        self.browser.quit()