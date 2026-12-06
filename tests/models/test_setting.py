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
