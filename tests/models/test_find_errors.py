# -*- coding: utf-8 -*-
import pytest
from numpy import nan
from pandas import DataFrame

from models import FindErrorsModel

COLUMNS = {
    'nota': '# Nota Entreg.', 'desc_dist': 'Descripción del Distribuidor',
    'precio': 'Precio de Venta', 'venta_f_f': 'Vta. Final a Facturar',
    'coment_v': 'Comentario sobre la Venta', 'desc_tipo_v': 'Descripc. Tipo de Vta.',
    'idfp': 'ID. F.P', 'vls_c': 'Vales de Cortesia', 'vls_d': 'Vales Con Denominación',
    'nombre_cliente': 'Nombre del Cliente', 'forma_p': 'Forma de Pago', 'iva': '% IVA',
    'kilos': 'Kilos', 'litros': 'Litros', 'n_dist': 'No. Dist',
    'descuento': 'Descuento Otorgado', 'no_client': 'No. Cliente', 'id_bom': 'ID. Bom',
    'servicio': 'Tipo de Servicio', 'cilindro': 'Cilindro Portatil'
}
C = COLUMNS
PUBLIC_CLIENT_OPTION = 5


def build(rows: list[tuple]) -> DataFrame:
    """rows: (No. Cliente, No. Dist)"""
    df = DataFrame([
        {C['nota']: f'{i:07d}', C['no_client']: client, C['nombre_cliente']: f'CLIENTE {client}',
         C['n_dist']: dist, C['desc_dist']: f'CM-{dist}', C['desc_tipo_v']: 'CONTADO'}
        for i, (client, dist) in enumerate(rows, start=1)
    ])
    df.insert(0, 'Fila', range(9, 9 + len(df)))
    return df


def flagged(df: DataFrame) -> list[tuple]:
    result = FindErrorsModel(COLUMNS, df).analizar(PUBLIC_CLIENT_OPTION)
    return [(row[C['no_client']], row[C['n_dist']]) for _, row in result.iterrows()]


@pytest.mark.parametrize("client, dist", [
    ("0000002", "397"), ("0000002", "442"), ("0000002", "813"),   # PORTATIL
    ("0014595", "565"), ("0014595", "805"),                     # AUTOTANQUE
    ("0071260", "006"), ("0071261", "0F2"),                     # ESTACION
    ("0090007", "0F2"), ("0090007", "704"),                     # exception: ESTACION and AUTOTANQUE
    ("0071249", "006"),                                         # ESTACION Pakal-Na
    ("0090007", "409"), ("0014595", "409"),                     # AUTOTANQUE 409
    ("0000002", "404"),                                         # PORTATIL 404
    ("0070858", "003"),                                         # TIENDA: the store's own public client
])
def test_public_client_with_a_distributor_of_its_type_is_valid(client, dist):
    assert flagged(build([(client, dist)])) == []


@pytest.mark.parametrize("client, dist", [
    ("0000002", "565"),   # user example: autotanque with the portable public client
    ("0000002", "003"),   # store's public client changed, 0000002 is no longer valid there
    ("0000002", "0F2"),
    ("0014595", "0F1"),
    ("0071260", "565"),
    ("0090007", "482"),   # distributor 482 no longer exists
    ("0090007", "397"),
    ("0071249", "565"),
    ("0070858", "397"),   # the store's client is only valid at the store
])
def test_public_client_with_a_distributor_of_another_type_is_an_error(client, dist):
    assert flagged(build([(client, dist)])) == [(client, dist)]


@pytest.mark.parametrize("client, dist", [
    ("0003090", "565"),   # regular client
    ("0067355", "565"),   # old public client codes are not checked
    (nan, "565"),
])
def test_clients_that_are_not_public_are_not_checked(client, dist):
    assert flagged(build([(client, dist)])) == []


def test_numeric_cells_are_compared_as_codes():
    df = build([(2.0, 565), (2.0, 397), ("0000002", 6)])

    assert flagged(df) == [(2.0, 565), ("0000002", 6)]


def test_result_shows_the_expected_distributor_type():
    df = build([("0003090", "565"), ("0000002", "565"), ("0090007", "397"), ("0070858", "397")])

    result = FindErrorsModel(COLUMNS, df).analizar(PUBLIC_CLIENT_OPTION)

    assert list(result.columns) == [
        "Fila", C['nota'], C['no_client'], C['nombre_cliente'], C['n_dist'], C['desc_dist'],
        C['desc_tipo_v'], "Tipo de distribuidor esperado"
    ]
    assert list(result["Fila"]) == [10, 11, 12]
    assert list(result["Tipo de distribuidor esperado"]) == ["PORTATIL", "AUTOTANQUE / ESTACION", "TIENDA"]
