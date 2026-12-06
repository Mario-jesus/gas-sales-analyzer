# -*- coding: utf-8 -*-
from typing import Literal
from pandas import DataFrame, pivot_table
from .types import DataFrameType

GroupByType = Literal["forma_p", "desc_dist", "desc_dist_client"]
# Column keys of each grouping, outermost level first.
GROUPINGS: dict[str, list[str]] = {
    "forma_p": ["forma_p"],
    "desc_dist": ["desc_dist", "forma_p"],
    "desc_dist_client": ["desc_dist", "nombre_cliente", "forma_p"],
}
# Header of a grouping column; keys not listed here use the configured Excel column name.
GROUP_LABELS: dict[str, str] = {"forma_p": "Forma de pago"}
EMPTY_GROUP_LABEL = "(VACÍO)"


class AnalyzePaymentMethodModel:

    __filtered_df: DataFrame | None = None

    def __init__(self, columns, dataframe) -> None:
        self.__cols: DataFrameType = columns
        self.df: DataFrame = dataframe
        self.__create_invoice_column()

    def __create_invoice_column(self) -> None:
        if not isinstance(self.df, DataFrame): return
        comments = self.df[self.__cols['coment_v']]
        mask = (
            (
                comments.str.contains("FACTURA", na=False, case=False) |
                comments.str.contains("(?<![A-Z])FACT(?![A-Z])", na=False, case=False)
            ) &
            ~(
                comments.str.contains("NO FACTURA", na=False, case=False) |
                comments.str.contains("NO FACT(?![A-Z])", na=False, case=False)
            )
        )
        self.df['Factura'] = "NO"
        self.df.loc[mask, 'Factura'] = "FACTURA"

    def __set_filtered_dataframe(self, idfp: str, dist: str) -> None:
        dataframe = self.df[
            [
                'Fila', self.__cols['nota'], self.__cols['nombre_cliente'],
                self.__cols['forma_p'], self.__cols['idfp'], self.__cols['venta_f_f'],
                self.__cols['desc_tipo_v'], self.__cols['desc_dist'],
                'Factura'
            ]
        ][
            (self.df[self.__cols['idfp']].isnull() != True) &
            (self.df[self.__cols['n_dist']].isnull() != True)
        ]
        if idfp != "TODOS":
            dataframe = dataframe[dataframe[self.__cols['idfp']] == idfp]
        if dist != "TODOS":
            dataframe = dataframe[dataframe[self.__cols['desc_dist']] == dist]
        self.__filtered_df = dataframe

    def _payment_method_data(self) -> tuple[DataFrame, dict[str, int | float]]:
        if self.__filtered_df is None:
            self.__set_filtered_dataframe("TODOS", "TODOS")
        sum: float = round(self.__filtered_df[self.__cols['venta_f_f']].sum(), 2)
        cnts: int = self.__filtered_df['Fila'].count()
        bill: int = self.__filtered_df['Factura'][self.__filtered_df['Factura'] == 'FACTURA'].count()
        return (self.__filtered_df, {'summatory': sum, 'counts': cnts, 'billings': bill})

    def _grouped_payment_method_data(self, group_by: GroupByType = "forma_p") -> tuple[DataFrame, dict[str, int | float]]:
        if self.__filtered_df is None:
            self.__set_filtered_dataframe("TODOS", "TODOS")
        keys = GROUPINGS[group_by]
        columns = [self.__cols[key] for key in keys]
        labels = [GROUP_LABELS.get(key, self.__cols[key]) for key in keys]
        if self.__filtered_df.empty:
            # pivot_table cannot name the columns of an empty result; show an empty table instead of failing.
            return (DataFrame(columns=labels + ['Sumatoria', 'Conteos', 'Facturan']),
                    {"summatory": 0, "counts": 0, "billings": 0})
        # Rows without a value in a grouping column are kept under their own label so totals still add up.
        filtered = self.__filtered_df.assign(**{
            column: self.__filtered_df[column].fillna(EMPTY_GROUP_LABEL) for column in columns
        })
        out: DataFrame = pivot_table(
            data=filtered,
            index=columns,
            values=[self.__cols['venta_f_f']],
            aggfunc=['sum', 'count']
        )
        out.columns = ['Sumatoria', 'Conteos']
        billings = filtered[filtered["Factura"] == "FACTURA"].groupby(columns)["Factura"].count()
        out["Facturan"] = billings.reindex(out.index)
        out = out.reset_index()
        out.columns = labels + ['Sumatoria', 'Conteos', 'Facturan']
        out = out.fillna(0)
        out["Facturan"] = out["Facturan"].astype(int)
        sum: float = round(out["Sumatoria"].sum(), 2)
        cnts: int = out["Conteos"].sum()
        bill: int = out["Facturan"].sum()
        return (out, {"summatory": sum, "counts": cnts, "billings": bill})

    def get_list_dist(self) -> list[str]:
        return self.df[self.__cols['desc_dist']].dropna().unique().tolist()

    def analyze_paymentmethod(self, idfp: str, dist: str, group_by: GroupByType | None) -> tuple[DataFrame, dict[str, int | float]]:
        self.__set_filtered_dataframe(idfp, dist)
        return self._grouped_payment_method_data(group_by) if group_by else self._payment_method_data()
