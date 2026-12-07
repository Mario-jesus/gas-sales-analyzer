# -*- coding: utf-8 -*-
from pandas import pivot_table, DataFrame
from .types import DataFrameType

# Public clients and distributors shown in this screen (and listed in its selectors).
# 0067355 and 0067549 are old codes replaced by 0071260 and 0071261.
KILOS_OF_SEASONS_CLIENTS = ["0090007", "0071260", "0071261", "0071249", "0014595", "0000002"]
KILOS_OF_SEASONS_DISTRIBUTORS = ["0F1", "0F2", "006", "409", "565", "704", "743", "805", "821"]

class KilosOfSeasonsModel:

    __filtered_df: DataFrame | None = None

    def __init__(self, columns: DataFrameType, dataframe: DataFrame) -> None:
        self.__cols = columns
        self.df = dataframe

    def __set_filtered_dataframe(self, current_client: str, current_n_dist: str) -> None:
        client_list = KILOS_OF_SEASONS_CLIENTS
        dist_list = KILOS_OF_SEASONS_DISTRIBUTORS
        dataframe = self.df[
            [
                'Fila', self.__cols['nota'], self.__cols['nombre_cliente'],
                self.__cols['no_client'], self.__cols['n_dist'], self.__cols['desc_dist'], self.__cols['desc_tipo_v'],
                self.__cols['kilos'], self.__cols['litros'], self.__cols['venta_f_f']
            ]
        ][
            (self.df[self.__cols['no_client']].isnull() != True) &
            (self.df[self.__cols['n_dist']].isnull() != True) &
            (self.df[self.__cols['no_client']].isin(client_list)) &
            (self.df[self.__cols['n_dist']].isin(dist_list))
        ]
        if current_client == "TODOS" and current_n_dist == "TODOS":
            pass
        elif current_client == "TODOS":
            dataframe = dataframe[self.df[self.__cols['n_dist']] == current_n_dist]
        elif current_n_dist == "TODOS":
            dataframe = dataframe[self.df[self.__cols['no_client']] == current_client]
        else:
            dataframe = dataframe[
                (self.df[self.__cols['n_dist']] == current_n_dist) &
                (self.df[self.__cols['no_client']] == current_client)
            ]
        self.__filtered_df = dataframe

    def __kilos_of_seasons_data(self) -> tuple[DataFrame, int]:
        if self.__filtered_df is None:
            self.__set_filtered_dataframe("TODOS", "TODOS")
        serv = self.__filtered_df['Fila'].count()
        return (self.__filtered_df,  serv)

    def __grouped_kilos_of_seasons_data(self) -> tuple[DataFrame, int]:
        if self.__filtered_df is None:
            self.__set_filtered_dataframe("TODOS", "TODOS")
        serv = self.__filtered_df['Fila'].count()
        desc_dist = self.__cols['desc_dist']
        # A missing description must not drop rows from the grouped totals.
        filtered = self.__filtered_df.assign(**{desc_dist: self.__filtered_df[desc_dist].fillna("(VACÍO)")})
        out = pivot_table(data=filtered, index=[
            self.__cols['no_client'], self.__cols['n_dist'], desc_dist, self.__cols['desc_tipo_v']
        ], values=[
                self.__cols['kilos'], self.__cols['litros'], self.__cols['venta_f_f']
        ], aggfunc="sum", margins=False, margins_name='Total')
        out = out.reset_index()
        return (out,  serv)

    def analyze_kilos_of_seasons(self, current_client: str, current_id_bom: str, group: bool) -> tuple[DataFrame, int]:
        self.__set_filtered_dataframe(current_client, current_id_bom)
        if group: return self.__grouped_kilos_of_seasons_data()
        return self.__kilos_of_seasons_data()
