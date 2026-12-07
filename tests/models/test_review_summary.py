# -*- coding: utf-8 -*-
import pytest
from numpy import nan
from pandas import DataFrame, concat

from models import ReviewSummaryModel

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


@pytest.fixture
def dataframe() -> DataFrame:
    c = COLUMNS
    rows = [
        # IDFP error (CONTADO without IDFP); wrong service for dist 100 (PORTATIL in minority tie)
        {c['nota']: '0000001', c['desc_tipo_v']: 'CONTADO', c['idfp']: nan, c['servicio']: 'PORTATIL',
         c['n_dist']: '100', c['iva']: 16, c['kilos']: 10.0, c['litros']: 18.5, c['precio']: 20.0,
         c['venta_f_f']: 200.0, c['nombre_cliente']: 'A'},
        # IDFP error (CREDITO with EF); price difference ESTACIONARIO IVA 8 (95 / 10 != 10)
        {c['nota']: '0000002', c['desc_tipo_v']: 'CREDITO', c['idfp']: 'EF', c['servicio']: 'ESTACIONARIO',
         c['n_dist']: '100', c['iva']: 8, c['kilos']: 5.4, c['litros']: 10.0, c['precio']: 10.0,
         c['venta_f_f']: 95.0, c['nombre_cliente']: 'B'},
        # Missing delivery note with client; PD payment id
        {c['nota']: nan, c['desc_tipo_v']: 'CONTADO', c['idfp']: 'PD', c['servicio']: nan,
         c['n_dist']: nan, c['iva']: 16, c['kilos']: 0.0, c['litros']: 0.0, c['precio']: 20.0,
         c['venta_f_f']: 0.0, c['nombre_cliente']: 'C'},
        # Portable cylinder service from a non-station distributor; no price difference
        {c['nota']: '0000004', c['desc_tipo_v']: 'CONTADO', c['idfp']: 'TA', c['servicio']: 'C. PORTATIL',
         c['n_dist']: '200', c['iva']: 16, c['kilos']: 5.4, c['litros']: 10.0, c['precio']: 10.0,
         c['venta_f_f']: 100.0, c['nombre_cliente']: 'D'},
    ]
    df = DataFrame(rows)
    for key in ('vls_c', 'vls_d', 'cilindro', 'descuento', 'forma_p', 'desc_dist'):
        df[c[key]] = nan
    df[c['coment_v']] = 'nan'
    # Portable public client sold by distributor 200, which is not a portable distributor
    df[c['no_client']] = [nan, nan, nan, '0000002']
    df.insert(0, 'Fila', range(9, 9 + len(df)))
    return df


def test_summary_lists_only_checks_with_errors_starting_with_row_count(dataframe):
    summary = ReviewSummaryModel(COLUMNS, dataframe).summarize()

    assert list(summary.columns) == ["Filas", "Revisión", "Dónde revisar", "Estado"]
    assert [tuple(row) for row in summary.itertuples(index=False)] == [
        (2, "IDFP", "Analizar errores > IDFP", "Con errores"),
        (1, "#NOTA", "Analizar errores > #NOTA", "Con errores"),
        (1, "PD", "Analizar errores > PD", "Con errores"),
        (1, "Tipo Servicio", "Analizar errores > Tipo Servicio", "Con errores"),
        (1, "Servicio incorrecto", "Analizar errores > Servicio incorrecto", "Con errores"),
        (1, "Cliente público", "Analizar errores > Cliente público", "Con errores"),
        (1, "Diferencia de precio ESTACIONARIO IVA al 8", "Analizar ventas > IVA al 8 > ESTACIONARIO", "Con errores"),
    ]


def test_summary_lists_invoices_of_2000_or_more_but_not_no_invoice_rows(dataframe):
    c = COLUMNS
    extra = DataFrame([
        {'Fila': 20, c['nota']: '0000020', c['desc_tipo_v']: 'CONTADO', c['forma_p']: 'EFECTIVO', c['idfp']: 'EF',
         c['venta_f_f']: 2500.0, c['coment_v']: 'FACTURA', c['nombre_cliente']: 'E'},
        {'Fila': 21, c['nota']: '0000021', c['desc_tipo_v']: 'CONTADO', c['forma_p']: 'EFECTIVO', c['idfp']: 'EF',
         c['venta_f_f']: 3000.0, c['coment_v']: 'NO FACTURA', c['nombre_cliente']: 'F'},
    ])
    dataframe = concat([dataframe, extra], ignore_index=True)

    summary = ReviewSummaryModel(COLUMNS, dataframe).summarize()

    assert tuple(summary.iloc[-1]) == (1, "Facturas de 2,000 o más", "Analizar facturas > FACTURA", "Por revisar")
    assert not summary["Dónde revisar"].str.contains("NO FACTURA").any()
    assert list(summary["Revisión"][:-1]) == [
        "IDFP", "#NOTA", "PD", "Tipo Servicio", "Servicio incorrecto", "Cliente público",
        "Diferencia de precio ESTACIONARIO IVA al 8",
    ]


def test_summary_checks_the_vat_of_every_persisted_sale_price(dataframe):
    # Fixture prices: 20.0 with VAT 16 (rows 9 and 11), 10.0 with VAT 8 (row 10) and 10.0 with VAT 16 (row 12).
    prices = {"litro_8": 20.0, "litro_16": 10.0, "kilo_8": None, "kilo_16": 99.0}

    summary = ReviewSummaryModel(COLUMNS, dataframe, prices).summarize()

    vat_rows = [tuple(row) for row in summary.itertuples(index=False) if row[2].startswith("Analizar IVA")]
    assert vat_rows == [
        (2, "Precio 20.0 con IVA distinto de 8", "Analizar IVA > LITRO > IVA al 8", "Con errores"),
        (1, "Precio 10.0 con IVA distinto de 16", "Analizar IVA > LITRO > IVA al 16", "Con errores"),
    ]
    # Placed after the price differences and before the invoices.
    names = list(summary["Revisión"])
    assert names.index("Precio 20.0 con IVA distinto de 8") == names.index("Diferencia de precio ESTACIONARIO IVA al 8") + 1


def test_persisted_price_missing_from_the_file_is_reported_as_outdated(dataframe):
    # 99.0 is not sold in the fixture: the saved price is probably from another week.
    prices = {"litro_8": 20.0, "litro_16": None, "kilo_8": 99.0, "kilo_16": None}

    summary = ReviewSummaryModel(COLUMNS, dataframe, prices).summarize()

    rows = [tuple(row) for row in summary.itertuples(index=False)]
    assert (0, "Precio Kilo IVA 8 (99.0)", "Configuración > Precios de venta", "Precio no encontrado en el archivo") in rows
    assert (2, "Precio 20.0 con IVA distinto de 8", "Analizar IVA > LITRO > IVA al 8", "Con errores") in rows
    assert not any(row[1] == "Precio 99.0 con IVA distinto de 8" for row in rows)


def test_price_check_that_cannot_run_is_reported(dataframe):
    dataframe = dataframe.drop(columns=[COLUMNS['precio']])

    summary = ReviewSummaryModel(COLUMNS, dataframe, {"litro_8": 20.0}).summarize().set_index("Revisión")

    assert summary.loc["Precio Litro IVA 8 (20.0)", "Estado"] == "No se pudo revisar: KeyError"
    assert summary.loc["Precio 20.0 con IVA distinto de 8", "Estado"] == "No se pudo revisar: KeyError"


def test_summary_without_persisted_sale_prices_has_no_vat_checks(dataframe):
    for prices in (None, {}, {"litro_8": None}):
        summary = ReviewSummaryModel(COLUMNS, dataframe, prices).summarize()

        assert not summary["Dónde revisar"].str.startswith("Analizar IVA").any()


def test_summary_is_empty_when_no_check_finds_errors(dataframe):
    clean = dataframe.iloc[0:0]

    summary = ReviewSummaryModel(COLUMNS, clean).summarize()

    assert summary.empty
    assert list(summary.columns) == ["Filas", "Revisión", "Dónde revisar", "Estado"]


def test_failing_check_is_reported_and_other_checks_still_run(dataframe):
    dataframe = dataframe.drop(columns=[COLUMNS['cilindro']])

    summary = ReviewSummaryModel(COLUMNS, dataframe).summarize().set_index("Revisión")

    assert summary.loc["IDFP", "Filas"] == 2
    assert summary.loc["IDFP", "Estado"] == "Con errores"
    assert summary.loc["Tipo Servicio", "Filas"] is None
    assert summary.loc["Tipo Servicio", "Estado"] == "No se pudo revisar: KeyError"


def test_summary_does_not_modify_the_loaded_dataframe(dataframe):
    original = dataframe.copy()

    ReviewSummaryModel(COLUMNS, dataframe).summarize()

    assert dataframe.equals(original)
