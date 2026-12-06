# -*- coding: utf-8 -*-
import pytest
from numpy import nan
from pandas import DataFrame

from models import AnalyzePaymentMethodModel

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
    # (idfp, forma_p, desc_dist, cliente, venta, comentario)
    rows = [
        ("EF", "EFECTIVO", "ESTACION PALENQUE", "PUBLICO GENERAL", 100.0, "FACTURA"),
        ("EF", "EFECTIVO", "ESTACION PALENQUE", "JUAN", 50.0, nan),
        ("TD", "TARJETA DE DEBITO", "ESTACION PALENQUE", "PUBLICO GENERAL", 30.0, "NO FACTURA"),
        ("EF", "EFECTIVO", "CM-397 PORTATILES", "JUAN", 20.0, "FACT"),
        ("TD", "TARJETA DE DEBITO", "CM-397 PORTATILES", "MARIA", 10.0, nan),
        ("TD", "TARJETA DE DEBITO", "CM-397 PORTATILES", nan, 5.0, nan),
    ]
    df = DataFrame([
        {C['idfp']: idfp, C['forma_p']: forma_p, C['desc_dist']: dist, C['nombre_cliente']: client,
         C['venta_f_f']: venta, C['coment_v']: comment, C['n_dist']: '003', C['nota']: f'{i:07d}',
         C['desc_tipo_v']: 'CONTADO'}
        for i, (idfp, forma_p, dist, client, venta, comment) in enumerate(rows, start=1)
    ])
    # A row without payment id is never part of this screen.
    df.loc[len(df)] = {C['idfp']: nan, C['forma_p']: nan, C['desc_dist']: "ESTACION PALENQUE",
                       C['nombre_cliente']: "JUAN", C['venta_f_f']: 999.0, C['coment_v']: nan,
                       C['n_dist']: '003', C['nota']: '0000099', C['desc_tipo_v']: 'CONTADO'}
    df.insert(0, 'Fila', range(9, 9 + len(df)))
    return df


def rows(df: DataFrame) -> list[tuple]:
    return [tuple(row) for row in df.itertuples(index=False)]


def test_without_grouping_lists_filtered_rows_and_totals(dataframe):
    model = AnalyzePaymentMethodModel(COLUMNS, dataframe)

    table, totals = model.analyze_paymentmethod("EF", "TODOS", None)

    assert list(table['Fila']) == [9, 10, 12]
    assert C['desc_dist'] in table.columns and C['nombre_cliente'] in table.columns
    assert totals == {'summatory': 170.0, 'counts': 3, 'billings': 2}


def test_group_by_payment_method_keeps_previous_layout(dataframe):
    model = AnalyzePaymentMethodModel(COLUMNS, dataframe)

    table, totals = model.analyze_paymentmethod("TODOS", "TODOS", "forma_p")

    assert list(table.columns) == ['Forma de pago', 'Sumatoria', 'Conteos', 'Facturan']
    assert rows(table) == [
        ("EFECTIVO", 170.0, 3, 2),
        ("TARJETA DE DEBITO", 45.0, 3, 0),
    ]
    assert totals == {'summatory': 215.0, 'counts': 3 + 3, 'billings': 2}


def test_group_by_distributor_shows_payment_method(dataframe):
    model = AnalyzePaymentMethodModel(COLUMNS, dataframe)

    table, totals = model.analyze_paymentmethod("TODOS", "TODOS", "desc_dist")

    assert list(table.columns) == ['Descripción del Distribuidor', 'Forma de pago', 'Sumatoria', 'Conteos', 'Facturan']
    assert rows(table) == [
        ("CM-397 PORTATILES", "EFECTIVO", 20.0, 1, 1),
        ("CM-397 PORTATILES", "TARJETA DE DEBITO", 15.0, 2, 0),
        ("ESTACION PALENQUE", "EFECTIVO", 150.0, 2, 1),
        ("ESTACION PALENQUE", "TARJETA DE DEBITO", 30.0, 1, 0),
    ]
    assert totals == {'summatory': 215.0, 'counts': 6, 'billings': 2}


def test_group_by_distributor_with_one_payment_method_selected(dataframe):
    model = AnalyzePaymentMethodModel(COLUMNS, dataframe)

    table, totals = model.analyze_paymentmethod("EF", "TODOS", "desc_dist")

    assert rows(table) == [
        ("CM-397 PORTATILES", "EFECTIVO", 20.0, 1, 1),
        ("ESTACION PALENQUE", "EFECTIVO", 150.0, 2, 1),
    ]
    assert totals == {'summatory': 170.0, 'counts': 3, 'billings': 2}


def test_group_by_distributor_then_client_shows_payment_method(dataframe):
    model = AnalyzePaymentMethodModel(COLUMNS, dataframe)

    table, totals = model.analyze_paymentmethod("TODOS", "TODOS", "desc_dist_client")

    assert list(table.columns) == [
        'Descripción del Distribuidor', 'Nombre del Cliente', 'Forma de pago', 'Sumatoria', 'Conteos', 'Facturan'
    ]
    assert rows(table) == [
        ("CM-397 PORTATILES", "(VACÍO)", "TARJETA DE DEBITO", 5.0, 1, 0),
        ("CM-397 PORTATILES", "JUAN", "EFECTIVO", 20.0, 1, 1),
        ("CM-397 PORTATILES", "MARIA", "TARJETA DE DEBITO", 10.0, 1, 0),
        ("ESTACION PALENQUE", "JUAN", "EFECTIVO", 50.0, 1, 0),
        # Same client paying with two methods gets one row per method.
        ("ESTACION PALENQUE", "PUBLICO GENERAL", "EFECTIVO", 100.0, 1, 1),
        ("ESTACION PALENQUE", "PUBLICO GENERAL", "TARJETA DE DEBITO", 30.0, 1, 0),
    ]
    assert totals == {'summatory': 215.0, 'counts': 6, 'billings': 2}


@pytest.mark.parametrize("group_by, labels", [
    ("forma_p", ['Forma de pago']),
    ("desc_dist", ['Descripción del Distribuidor', 'Forma de pago']),
    ("desc_dist_client", ['Descripción del Distribuidor', 'Nombre del Cliente', 'Forma de pago']),
])
def test_grouping_with_no_matching_rows_returns_empty_table(dataframe, group_by, labels):
    model = AnalyzePaymentMethodModel(COLUMNS, dataframe)

    table, totals = model.analyze_paymentmethod("TC", "ESTACION PALENQUE", group_by)

    assert table.empty
    assert list(table.columns) == labels + ['Sumatoria', 'Conteos', 'Facturan']
    assert totals == {'summatory': 0, 'counts': 0, 'billings': 0}


def test_payment_method_and_distributor_filters_apply_before_grouping(dataframe):
    model = AnalyzePaymentMethodModel(COLUMNS, dataframe)

    table, totals = model.analyze_paymentmethod("EF", "ESTACION PALENQUE", "desc_dist_client")

    assert rows(table) == [
        ("ESTACION PALENQUE", "JUAN", "EFECTIVO", 50.0, 1, 0),
        ("ESTACION PALENQUE", "PUBLICO GENERAL", "EFECTIVO", 100.0, 1, 1),
    ]
    assert totals == {'summatory': 150.0, 'counts': 2, 'billings': 1}
