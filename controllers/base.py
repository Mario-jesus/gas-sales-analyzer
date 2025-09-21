# -*- coding: utf-8 -*-
from pandas import DataFrame


class Base:

    def __init__(
            self, master, model: object, interface: object, theme: dict,
            columns: dict | None = None, dataframe: DataFrame | None = None
        ) -> None:
        self.df = dataframe
        self.model = model(columns, dataframe)
        self.interface = interface(master, theme)
        self.interface.analyze.config(command=self.handdle_action)
        self.check_dataframe()

    def destroy(self) -> None:
        self.interface.destroy()

    def check_dataframe(self) -> None:
        self.interface.activate_analyze(isinstance(self.df, DataFrame))

    def handdle_action(self) -> None:
        pass
