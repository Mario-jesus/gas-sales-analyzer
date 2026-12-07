# -*- coding: utf-8 -*-
"""Weekly sale prices the user can optionally persist: one per product (litro/kilo) and VAT (8/16)."""

SalePricesType = dict[str, float | None]

PRODUCTS = ["LITRO", "KILO"]
VATS = [8, 16]


def sale_price_key(product: str, vat: int) -> str:
    return f"{product.lower()}_{vat}"


# Ordered as shown in the configuration screen.
SALE_PRICE_LABELS: dict[str, str] = {
    sale_price_key(product, vat): f"{product.capitalize()} IVA {vat}" for product in PRODUCTS for vat in VATS
}


def parse_sale_prices(raw: dict[str, str]) -> SalePricesType:
    """Turn the text typed by the user into prices; empty means "not set". Raises ValueError on invalid input."""
    prices: SalePricesType = {}
    for key, label in SALE_PRICE_LABELS.items():
        text = (raw.get(key) or "").strip()
        if not text:
            prices[key] = None
            continue
        try:
            value = float(text.replace(",", "."))
        except ValueError:
            value = None
        if value is None or value <= 0:
            raise ValueError(f"Precio de venta no válido en '{label}': {text}")
        prices[key] = value
    return prices


def load_sale_prices() -> SalePricesType:
    """Prices persisted in setting.config; empty when the user has not saved any."""
    from .file import File
    return File().get_data("sale_prices") or {}
