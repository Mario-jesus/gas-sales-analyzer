# -*- coding: utf-8 -*-
import pytest
from pandas import DataFrame

from models import AnalyzeQuantityServicesModel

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
    rows = [("PORTATIL", "397"), ("PORTATIL", "397"), ("PORTATIL", "809"), ("ESTACIONARIO", "565")]
    df = DataFrame([
        {C['servicio']: service, C['n_dist']: dist, C['nota']: f'{i:07d}', C['nombre_cliente']: 'A',
         C['desc_tipo_v']: 'CONTADO'}
        for i, (service, dist) in enumerate(rows, start=1)
    ])
    df.insert(0, 'Fila', range(9, 9 + len(df)))
    return df


def test_grouped_services_per_distributor(dataframe):
    table, total = AnalyzeQuantityServicesModel(COLUMNS, dataframe).analyze_quantity_services("PORTATIL", "TODOS", True)

    assert [tuple(row) for row in table.itertuples(index=False)] == [("PORTATIL", "397", 2), ("PORTATIL", "809", 1)]
    assert total == 3


def test_grouped_service_without_rows_returns_empty_table(dataframe):
    table, total = AnalyzeQuantityServicesModel(COLUMNS, dataframe).analyze_quantity_services("C. UNIDAD", "TODOS", True)

    assert table.empty
    assert list(table.columns) == [C['servicio'], C['n_dist'], 'Cantidad']
    assert total == 0
