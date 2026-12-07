# -*- coding: utf-8 -*-
from typing import TypedDict, Literal

ThemeLiteralType = Literal[
    "random_dark_themes",
    "random_light_themes",
    "dark_purple",
    "dark_blue",
    "dark_gray",
    "dark_olive",
    "dark_slate",
    "dark_red",
    "light_blue",
    "light_salmon",
    "light_rose",
    "light_yellow",
    "light_green",
    "light_melon"
]
FileDataLiteralType = Literal[
    "sheet_data",
    "columns",
    "theme",
    "ciphered_login_data",
    "sale_prices"
]


class SheetDataType(TypedDict):
    sheet_name: str
    start_header: int


class DataFrameType(TypedDict):
    nota: str
    desc_dist: str
    precio: str
    venta_f_f: str
    coment_v: str
    desc_tipo_v: str
    idfp: str
    vls_c: str
    vls_d: str
    nombre_cliente: str
    forma_p: str
    iva: str
    kilos: str
    litros: str
    n_dist: str
    descuento: str
    no_client: str
    id_bom: str
    servicio: str
    cilindro: str


class FileDataType(TypedDict):
    sheet_data: SheetDataType | None
    columns: DataFrameType | None
    theme: ThemeLiteralType | None
    ciphered_login_data: str | None
    sale_prices: dict[str, float | None]
