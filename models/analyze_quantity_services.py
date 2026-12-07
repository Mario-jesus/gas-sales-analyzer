# -*- coding: utf-8 -*-
from pandas import pivot_table, DataFrame
from .types import DataFrameType

class AnalyzeQuantityServicesModel:

    __filtered_df: DataFrame | None = None

    def __init__(self, columns: DataFrameType, dataframe: DataFrame) -> None:
        self.__cols = columns
        self.df = dataframe

    def __set_filtered_dataframe(self, current_service: str, current_n_dist: str) -> None:
        list_services = ['PORTATIL', 'ESTACIONARIO', 'C. UNIDAD']
        dataframe = self.df[
            [
                'Fila', self.__cols['servicio'], self.__cols['n_dist'], self.__cols['nota'], self.__cols['nombre_cliente'], self.__cols['desc_tipo_v']
            ]
        ][
            (self.df[self.__cols['servicio']].isnull() != True) &
            (self.df[self.__cols['n_dist']].isnull() != True) &
            (self.df[self.__cols['servicio']].isin(list_services))
        ]
        if current_n_dist == "TODOS":
            dataframe = dataframe[self.df[self.__cols['servicio']] == current_service]
        else:
            dataframe = dataframe[
                (self.df[self.__cols['n_dist']] == current_n_dist) &
                (self.df[self.__cols['servicio']] == current_service)
            ]
        self.__filtered_df = dataframe

    def __quantity_services_data(self) -> tuple[DataFrame, int]:
        df = self.__filtered_df
        if df is None: return (DataFrame(), 0)
        serv = df['Fila'].count()
        return (df, serv)

    def __grouped_quantity_services_data(self) -> tuple[DataFrame, int]:
        df = self.__filtered_df
        columns = [self.__cols['servicio'], self.__cols['n_dist'], 'Cantidad']
        if df is None or df.empty:
            # pivot_table cannot name the columns of an empty result; show an empty table instead of failing.
            return (DataFrame(columns=columns), 0)
        serv = df['Fila'].count()
        out = pivot_table(data=df, index=[
            self.__cols['servicio'], self.__cols['n_dist']
        ], values=[
            'Fila'
        ], aggfunc="count", margins=False, margins_name='Total')
        out = out.reset_index()
        out.columns = columns
        return (out,  serv)

    def get_dists(self) -> dict[str, list[str]]:
        get_dist = lambda service: self.df[self.__cols['n_dist']][self.df[self.__cols['servicio']] == service].dropna().unique().tolist()
        services = {}
        for service in ['PORTATIL', 'ESTACIONARIO', 'C. UNIDAD']:
            services.update({service: get_dist(service)})
        return services

    def analyze_quantity_services(self, current_service: str, current_n_dist: str, group: bool) -> tuple[DataFrame, int]:
        self.__set_filtered_dataframe(current_service, current_n_dist)
        if group:
            return self.__grouped_quantity_services_data()
        return self.__quantity_services_data()
