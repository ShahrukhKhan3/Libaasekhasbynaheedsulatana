import re

import pytest
from playwright.sync_api import expect
from Pages.home_page import HomePage
from Pages.Product_page import ProductPage
from Pages.Product_detailpage import ProductDetailPage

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
def test_product_details(page):
    HomePage(page).open()
    ProductPage(page).open_product("chrizma Emroiderd 3pc").product_details()
    expect(page).to_have_url(re.compile(r"/product/"))
def test_product_details_name(page):
    detail = ProductDetailPage(page)
    expect(detail.product_name).to_have_text("chrizma Emroiderd 3pc")
    expect(detail.product_price).to_contain_text("7,200")
    expect(detail.add_to_cart_button).to_be_visible()
