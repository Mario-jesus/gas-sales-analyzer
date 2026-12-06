# -*- coding: utf-8 -*-
from typing import Callable
from pandas import DataFrame
from .types import DataFrameType
from .find_errors import FindErrorsModel
from .analyze_type_sale import AnalyzeTypeSaleModel

# Option labels must match the comboboxes of the screens the user is sent to.
FIND_ERRORS_MENU = "Analizar errores"
FIND_ERRORS_OPTIONS = ["IDFP", "#NOTA", "PD", "Tipo Servicio", "Servicio incorrecto", "Cliente público"]
TYPE_SALE_MENU = "Analizar ventas"
TYPE_SALE_VAT_OPTIONS = ["IVA al 8", "IVA al 16"]
TYPE_SALE_OPTIONS = ["ESTACIONES", "ESTACIONARIO", "PORTATIL"]

SUMMARY_COLUMNS = ["Filas", "Revisión", "Dónde revisar", "Estado"]


class ReviewSummaryModel:
    """Runs every check that needs no user input and reports only how many rows each one found."""

    def __init__(self, columns: DataFrameType, dataframe: DataFrame) -> None:
        self._columns = columns
        self.df = dataframe

    def __checks(self) -> list[tuple[str, str, Callable[[], DataFrame]]]:
        find_errors = FindErrorsModel(self._columns, self.df)
        type_sale = AnalyzeTypeSaleModel(self._columns, self.df)
        checks = []
        for index, option in enumerate(FIND_ERRORS_OPTIONS):
            checks.append((
                option,
                f"{FIND_ERRORS_MENU} > {option}",
                lambda index=index: find_errors.analizar(index)
            ))
        for vat_index, vat in enumerate(TYPE_SALE_VAT_OPTIONS):
            for sale_type in TYPE_SALE_OPTIONS:
                checks.append((
                    f"Diferencia de precio {sale_type} {vat}",
                    f"{TYPE_SALE_MENU} > {vat} > {sale_type}",
                    lambda vat_index=vat_index, sale_type=sale_type: type_sale.analyze_type_sale(vat_index, sale_type)
                ))
        return checks

    def summarize(self) -> DataFrame:
        """Return only the checks that found rows or could not run; empty when there is nothing to review."""
        rows = []
        for name, location, check in self.__checks():
            try:
                count = len(check())
                status = "Con errores"
            except Exception as error:
                # One broken check (e.g. a missing column) must not hide the results of the others,
                # and it is still reported because it was not verified to be error-free.
                count = None
                status = f"No se pudo revisar: {type(error).__name__}"
            if count == 0:
                continue
            rows.append([count, name, location, status])
        return DataFrame(rows, columns=SUMMARY_COLUMNS, dtype=object)
