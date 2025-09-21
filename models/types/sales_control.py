# -*- coding: utf-8 -*-
from typing import TypedDict
from pandas import DataFrame


class SalesControlType(TypedDict):
    liters: float
    kilos: float
    amount: float


class SalesControlDataType(TypedDict):
    df1: DataFrame
    df2: DataFrame
    sales_data: SalesControlType