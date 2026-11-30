import re

import pytest
from playwright.sync_api import expect
from Pages.home_page import HomePage



@pytest.mark.smoke
def test_home_page_loads(page):
    HomePage(page)
    expect(page).to_have_title(re.compile(r"Libas", re.IGNORECASE))

def test_dropdown(page):
    HomePage(page).dropdown()
def test_pagination(page):
    HomePage(page).pagination()
   
def test_product_page_loads(page):
    HomePage(page).open()


