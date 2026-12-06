# -*- coding: utf-8 -*-
import pytest
from numpy import nan
from pandas import DataFrame

from models import KilosOfSeasonsModel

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


@pytest.fixture
def dataframe() -> DataFrame:
    # (No. Cliente, No. Dist, Descripción, Tipo de venta, kilos, litros, importe)
    rows = [
        ("0090007", "0F2", "ESTACION PALENQUE", "CONTADO", 5.4, 10.0, 100.0),
        ("0090007", "0F2", "ESTACION PALENQUE", "CONTADO", 2.5, 5.0, 50.0),
        ("0014595", "565", "CM-565 AUTOTANQUE", "CREDITO", 54.0, 100.0, 1000.0),
        ("0014595", "805", nan, "CREDITO", 10.8, 20.0, 200.0),
        ("0003090", "565", "CM-565 AUTOTANQUE", "CONTADO", 1.0, 1.0, 1.0),  # not a listed client
    ]
    df = DataFrame([
        {C['no_client']: client, C['n_dist']: dist, C['desc_dist']: desc, C['desc_tipo_v']: sale,
         C['kilos']: kilos, C['litros']: liters, C['venta_f_f']: amount,
         C['nota']: f'{i:07d}', C['nombre_cliente']: f'CLIENTE {client}'}
        for i, (client, dist, desc, sale, kilos, liters, amount) in enumerate(rows, start=1)
    ])
    df.insert(0, 'Fila', range(9, 9 + len(df)))
    return df


def test_rows_show_distributor_description_right_after_distributor_number(dataframe):
    table, total = KilosOfSeasonsModel(COLUMNS, dataframe).analyze_kilos_of_seasons("TODOS", "TODOS", False)

    assert list(table.columns) == [
        'Fila', C['nota'], C['nombre_cliente'], C['no_client'], C['n_dist'], C['desc_dist'],
        C['desc_tipo_v'], C['kilos'], C['litros'], C['venta_f_f']
    ]
    assert list(table['Fila']) == [9, 10, 11, 12]
    assert total == 4


def test_grouped_rows_show_distributor_description_right_after_distributor_number(dataframe):
    table, total = KilosOfSeasonsModel(COLUMNS, dataframe).analyze_kilos_of_seasons("TODOS", "TODOS", True)

    assert list(table.columns) == [
        C['no_client'], C['n_dist'], C['desc_dist'], C['desc_tipo_v'], C['kilos'], C['litros'], C['venta_f_f']
    ]
    assert [tuple(row) for row in table.itertuples(index=False)] == [
        ("0014595", "565", "CM-565 AUTOTANQUE", "CREDITO", 54.0, 100.0, 1000.0),
        # A missing description must not drop the row from the totals.
        ("0014595", "805", "(VACÍO)", "CREDITO", 10.8, 20.0, 200.0),
        ("0090007", "0F2", "ESTACION PALENQUE", "CONTADO", 7.9, 15.0, 150.0),
    ]
    assert total == 4
