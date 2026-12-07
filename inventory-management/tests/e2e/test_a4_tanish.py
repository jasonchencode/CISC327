from uuid import uuid4

from playwright.sync_api import Page, expect


def test_record_incoming_stock(page: Page):
    sku = f"A4-{uuid4().hex[:10]}"

    page.goto("http://127.0.0.1:5000/")
    page.get_by_role("link", name="Products", exact=True).click()
    page.get_by_label("Name", exact=True).fill("Receiving Test Item")
    page.get_by_label("SKU", exact=True).fill(sku)
    page.get_by_label("Unit Price", exact=True).fill("12.50")
    page.get_by_label("Quantity on Hand", exact=True).fill("10")
    page.get_by_role("button", name="Add Product").click()

    product_row = page.get_by_role("row").filter(
        has=page.get_by_role("cell", name=sku, exact=True)
    )
    product_cells = product_row.get_by_role("cell")
    expect(product_cells.nth(4)).to_have_text("10")
    product_id = product_cells.nth(0).inner_text().strip()

    page.get_by_role("link", name="Transactions", exact=True).click()
    page.get_by_label("Product ID", exact=True).fill(product_id)
    page.locator('select[name="type"]').select_option(value="IN")
    page.get_by_label("Quantity", exact=True).fill("5")
    page.get_by_role("button", name="Record", exact=True).click()

    product_id_cell = page.locator("td:nth-child(2)").and_(
        page.get_by_role("cell", name=product_id, exact=True)
    )
    transaction_row = page.get_by_role("row").filter(has=product_id_cell)
    transaction_cells = transaction_row.get_by_role("cell")
    expect(transaction_cells.nth(3)).to_have_text("IN")
    expect(transaction_cells.nth(4)).to_have_text("5")

    page.get_by_role("link", name="Products", exact=True).click()
    expect(product_cells.nth(4)).to_have_text("15")


def test_reject_supplier_with_invalid_email(page: Page):
    supplier_name = f"A4 Supplier {uuid4().hex[:10]}"

    page.goto("http://127.0.0.1:5000/")
    page.get_by_role("link", name="Suppliers", exact=True).click()
    page.get_by_label("Name", exact=True).fill(supplier_name)
    email_input = page.get_by_label("Contact Email", exact=True)
    email_input.fill("not-an-email")
    page.get_by_role("button", name="Add Supplier", exact=True).click()

    expect(email_input).to_be_focused()
    assert email_input.evaluate("(input) => input.validity.typeMismatch")

    page.reload()
    expect(page.get_by_role("cell", name=supplier_name, exact=True)).to_have_count(0)
