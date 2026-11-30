import re
from playwright.sync_api import Locator, Page
class ProductPage:
    def __init__(self, page: Page):
        self.page = page

    def open_product(self, name: str) -> ProductPage:
        # Product cards can have several links (image + title); click the first.
        self.page.get_by_role("link", name=name, exact=True).first.click()
        return ProductPage(self.page)


