# -*- coding: utf-8 -*-
from pandas import DataFrame, api

from models import SettingModel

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
SHEET = {"sheet_name": "Hoja1", "start_header": 1}


def write_report(path, rows: list[dict]) -> None:
    """Write a sheet with the report's two header rows (second row empty) followed by the data."""
    headers = list(COLUMNS.values())
    body = [headers, [None] * len(headers)] + [[row.get(h) for h in headers] for row in rows]
    DataFrame(body).to_excel(path, sheet_name="Hoja1", header=False, index=False)


def test_failed_open_does_not_keep_the_previous_file(tmp_path):
    first, second = tmp_path / "first.xlsx", tmp_path / "second.xlsx"
    write_report(first, [{COLUMNS['nota']: '0000001', COLUMNS['venta_f_f']: 100.0}])
    DataFrame([[1]]).to_excel(second, sheet_name="OtraHoja", header=False, index=False)
    model = SettingModel(SHEET, COLUMNS)
    assert model.open(str(first))

    assert model.open(str(second)) is False  # "Hoja1" does not exist in the second file

    assert model.get_dataframe() is None
    assert not any(model.evaluate_dataframe_columns().values())


def test_open_missing_file_returns_false(tmp_path):
    model = SettingModel(SHEET, COLUMNS)

    assert model.open(str(tmp_path / "missing.xlsx")) is False
    assert model.get_dataframe() is None


def test_file_without_a_configured_column_opens_and_reports_the_missing_column(tmp_path):
    path = tmp_path / "report.xlsx"
    write_report(path, [{COLUMNS['nota']: '0000001', COLUMNS['venta_f_f']: 100.0}])
    renamed = {**COLUMNS, 'no_client': 'Número de Cliente'}
    model = SettingModel(SHEET, renamed)

    assert model.open(str(path))

    status = model.evaluate_dataframe_columns()
    assert status['no_client'] is False
    assert all(ok for key, ok in status.items() if key != 'no_client')
    assert model.get_dataframe() is None


def test_amount_to_invoice_is_numeric_even_with_text_cells(tmp_path):
    path = tmp_path / "report.xlsx"
    write_report(path, [
        {COLUMNS['nota']: '0000001', COLUMNS['venta_f_f']: 2500.5},
        {COLUMNS['nota']: '0000002', COLUMNS['venta_f_f']: 'PENDIENTE'},
    ])
    model = SettingModel(SHEET, COLUMNS)

    assert model.open(str(path))

    amounts = model.get_dataframe()[COLUMNS['venta_f_f']]
    assert api.types.is_numeric_dtype(amounts)
    assert amounts.iloc[0] == 2500.5
    assert amounts.isna().iloc[1]
