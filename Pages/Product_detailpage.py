from playwright.sync_api import Page,expect


class ProductDetailPage:
    def __init__(self, page: Page):
        self.page = page
        # Locators from the live product page (WooCommerce).
        self.product_name = page.get_by_role("heading", level=1)
        expect(self.product_name).to_be_visible()
        self.product_price = page.locator(".sp-price-wrapper p.price")
        expect(self.product_price).to_be_visible()
        self.add_to_cart_button = page.get_by_role("button", name="Add to cart")

    def get_product_name(self) -> str:
        return self.product_name.inner_text().strip()

    def get_product_price(self) -> str:
        return self.product_price.inner_text().strip()

    def click_add_to_cart(self):
        self.add_to_cart_button.click()
        return self
