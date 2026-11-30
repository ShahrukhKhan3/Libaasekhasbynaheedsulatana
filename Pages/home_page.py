from playwright.sync_api import Page



class HomePage:
    def __init__(self, page: Page):
        self.page = page

    def open(self):
        # "/" resolves against base_url from pytest.ini.
        # "commit" returns as soon as the response starts; this site takes
        # ~100s to reach DOMContentLoaded, so locators/expect() do the waiting.
        self.page.goto("/", wait_until="commit")
        return self

    def dropdown(self):
        dropdown = self.page.locator("select[name='orderby']")
        dropdown.select_option("price-desc")
        dropdown.select_option("price")
        dropdown.select_option("date")
        dropdown.select_option("popularity")
        dropdown.select_option("rating")
        dropdown.select_option("menu_order")
        return self
    def pagination(self):
        pagination = self.page.locator("ul.page-numbers")
        pagination.locator("li").first.click()
        pagination.locator("li").last.click()
        return self
