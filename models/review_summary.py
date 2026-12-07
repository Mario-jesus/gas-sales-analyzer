# -*- coding: utf-8 -*-
from typing import Callable, NamedTuple
from pandas import DataFrame
from .types import DataFrameType
from .find_errors import FindErrorsModel
from .analyze_type_sale import AnalyzeTypeSaleModel
from .analyze_invoices import AnalyzeInvoicesModel
from .analyze_vat import AnalyzeVatModel
from .sale_prices import PRODUCTS, VATS, SALE_PRICE_LABELS, SalePricesType, sale_price_key

# Option labels must match the comboboxes of the screens the user is sent to.
FIND_ERRORS_MENU = "Analizar errores"
FIND_ERRORS_OPTIONS = ["IDFP", "#NOTA", "PD", "Tipo Servicio", "Servicio incorrecto", "Cliente público"]
TYPE_SALE_MENU = "Analizar ventas"
TYPE_SALE_VAT_OPTIONS = ["IVA al 8", "IVA al 16"]
TYPE_SALE_OPTIONS = ["ESTACIONES", "ESTACIONARIO", "PORTATIL"]
VAT_MENU = "Analizar IVA"
INVOICES_MENU = "Analizar facturas"
INVOICES_OPTIONS = ["FACTURA", "NO FACTURA"]
INVOICES_SUMMARY_OPTION = 0  # Only "FACTURA" (invoices of 2,000 or more) is relevant for the summary.

STATUS_ERRORS = "Con errores"
STATUS_TO_REVIEW = "Por revisar"
STATUS_PRICE_NOT_FOUND = "Precio no encontrado en el archivo"
SALE_PRICES_LOCATION = "Configuración > Precios de venta"

SUMMARY_COLUMNS = ["Filas", "Revisión", "Dónde revisar", "Estado"]


def vat_location(product: str, vat: int) -> str:
    return f"{VAT_MENU} > {product} > IVA al {vat}"


class Check(NamedTuple):
    name: str
    location: str
    status: str  # Status shown when the check is reported.
    run: Callable[[], DataFrame]
    # Most checks report rows they find; some report when they find none (e.g. an outdated price).
    report_when_empty: bool = False


class ReviewSummaryModel:
    """Runs every check that needs no user input and reports only how many rows each one found."""

    def __init__(self, columns: DataFrameType, dataframe: DataFrame, sale_prices: SalePricesType | None = None) -> None:
        self._columns = columns
        self.df = dataframe
        # Weekly prices persisted in the configuration; each one is checked against its VAT.
        self.sale_prices = sale_prices or {}

    def __checks(self) -> list[Check]:
        find_errors = FindErrorsModel(self._columns, self.df)
        type_sale = AnalyzeTypeSaleModel(self._columns, self.df)
        vat_model = AnalyzeVatModel(self._columns, self.df)
        invoices = AnalyzeInvoicesModel(self._columns, self.df)
        checks = []
        for index, option in enumerate(FIND_ERRORS_OPTIONS):
            checks.append(Check(
                option,
                f"{FIND_ERRORS_MENU} > {option}",
                STATUS_ERRORS,
                lambda index=index: find_errors.analizar(index)
            ))
        for vat_index, vat in enumerate(TYPE_SALE_VAT_OPTIONS):
            for sale_type in TYPE_SALE_OPTIONS:
                checks.append(Check(
                    f"Diferencia de precio {sale_type} {vat}",
                    f"{TYPE_SALE_MENU} > {vat} > {sale_type}",
                    STATUS_ERRORS,
                    lambda vat_index=vat_index, sale_type=sale_type: type_sale.analyze_type_sale(vat_index, sale_type)
                ))
        for product in PRODUCTS:
            for vat_rate in VATS:
                key = sale_price_key(product, vat_rate)
                price = self.sale_prices.get(key)
                if price is None:
                    continue
                # A current weekly price is always sold; if it is missing, it was probably not updated.
                checks.append(Check(
                    f"Precio {SALE_PRICE_LABELS[key]} ({price})",
                    SALE_PRICES_LOCATION,
                    STATUS_PRICE_NOT_FOUND,
                    lambda price=price: self.df[self.df[self._columns["precio"]] == price],
                    report_when_empty=True
                ))
                checks.append(Check(
                    f"Precio {price} con IVA distinto de {vat_rate}",
                    vat_location(product, vat_rate),
                    STATUS_ERRORS,
                    lambda price=price, vat_rate=vat_rate: vat_model.analyze_vat(price, vat_rate)
                ))
        checks.append(Check(
            "Facturas de 2,000 o más",
            f"{INVOICES_MENU} > {INVOICES_OPTIONS[INVOICES_SUMMARY_OPTION]}",
            STATUS_TO_REVIEW,
            lambda: invoices.analyze_invoices(INVOICES_SUMMARY_OPTION)
        ))
        return checks

    def summarize(self) -> DataFrame:
        """Return only the checks that found rows or could not run; empty when there is nothing to review."""
        rows = []
        for check in self.__checks():
            try:
                count = len(check.run())
                status = check.status
            except Exception as error:
                # One broken check (e.g. a missing column) must not hide the results of the others,
                # and it is still reported because it was not verified to be clean.
                count = None
                status = f"No se pudo revisar: {type(error).__name__}"
            if count is not None and (count == 0) != check.report_when_empty:
                continue
            rows.append([count, check.name, check.location, status])
        return DataFrame(rows, columns=SUMMARY_COLUMNS, dtype=object)
