import unittest

from selenium import webdriver
from selenium.webdriver.chrome.options import Options


class SeleniumTestCase(unittest.TestCase):

    def setUp(self):
        options = Options()
        options.add_argument("--window-size=1440,1000")

        self.browser = webdriver.Chrome(options=options)
        self.base_url = "http://127.0.0.1:8001"

    def tearDown(self):
        self.browser.quit()
