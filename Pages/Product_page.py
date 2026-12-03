from playwright.sync_api import Page, expect


class ProductPage:
    def __init__(self, page: Page):
        self.page = page
        # CSS class selectors need a "." before each class name.
        self.title = page.locator("h1.product_title.entry-title")

    def open_product(self, name: str):
        # Product cards can have several links (image + title); click the first.
        self.page.get_by_role("link", name=name, exact=True).first.click()
        return self

    def product_details(self):
        expect(self.title).to_be_visible()
        return self
