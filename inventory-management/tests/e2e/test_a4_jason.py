import os
import uuid
from playwright.sync_api import Page, expect

BASE_URL = os.environ.get("BASE_URL", "http://127.0.0.1:5000")


def unique_sku():
    return f"E2E-{uuid.uuid4().hex[:8]}"


def add_product(page: Page, name, sku, quantity):
    page.goto(f"{BASE_URL}/ui/products")
    page.get_by_label("Name").fill(name)
    page.get_by_label("SKU").fill(sku)
    page.get_by_label("Unit Price").fill("9.99")
    page.get_by_label("Quantity on Hand").fill(str(quantity))
    page.get_by_role("button", name="Add Product").click()


def test_delete_product(page: Page):
    """Success: a product created through the UI can be deleted."""
    sku = unique_sku()
    add_product(page, "Delete Me", sku, 5)

    row = page.locator(f"tr:has-text('{sku}')")
    expect(row).to_be_visible()

    row.get_by_role("button", name="Delete").click()

    expect(page.get_by_text(sku)).to_have_count(0)


def test_add_product_with_zero_stock(page: Page):
    """Boundary: a product with quantity 0 is accepted and listed with 0 stock."""
    sku = unique_sku()
    add_product(page, "Zero Stock Item", sku, 0)

    row = page.locator(f"tr:has-text('{sku}')")
    expect(row).to_be_visible()
    expect(row).to_contain_text("Zero Stock Item")
    expect(row.locator("td").nth(4)).to_have_text("0")