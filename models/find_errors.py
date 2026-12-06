# -*- coding: utf-8 -*-
from .types import DataFrameType
import pandas as pd

# Public clients ("clientes público") may only appear with distributors of their own type.
# Hardcoded for now; users will be able to edit them in the redesigned system.
# Distributor type -> (distributor numbers, public client numbers).
PUBLIC_CLIENT_RULES: dict[str, tuple[set[str], set[str]]] = {
    "AUTOTANQUE": ({"409", "821", "565", "704", "743", "805"}, {"0090007", "0014595"}),
    "ESTACION": ({"006", "0F1", "0F2"}, {"0090007", "0071249", "0071260", "0071261"}),
    "PORTATIL": (
        {"251", "278", "397", "404", "406", "442", "454", "475", "476", "495", "497", "595", "767", "802", "809", "813"},
        {"0000002"},
    ),
    # The store is a portable distributor with its own public client (it no longer uses 0000002).
    "PORTATIL TIENDA": ({"003"}, {"0070858"}),
}
EXPECTED_TYPE_COLUMN = "Tipo de distribuidor esperado"


def _code(value, width: int) -> str | None:
    """Normalize an Excel cell to a code: 565.0 -> "565", 6 -> "006", 2 -> "0000002", "0F1" stays."""
    if pd.isna(value):
        return None
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    text = str(value).strip()
    return text.zfill(width) if text.isdigit() else text


def _public_client_rules() -> tuple[dict[str, set[str]], dict[str, str]]:
    """Allowed distributors and expected type label for every public client."""
    allowed: dict[str, set[str]] = {}
    types: dict[str, list[str]] = {}
    for dist_type, (dists, clients) in PUBLIC_CLIENT_RULES.items():
        for client in clients:
            allowed.setdefault(client, set()).update(dists)
            types.setdefault(client, []).append(dist_type)
    return allowed, {client: " / ".join(names) for client, names in types.items()}


class FindErrorsModel:

    def __init__(self, columns: DataFrameType, dataframe: pd.DataFrame) -> None:
        self._columns = columns
        self.df = dataframe

    def analizar(self, men):
        (c_nota, desc_tipo_v, idfp, vls_c, vls_d, n_client, c_vfinal_f, c_forma_p, c_desc_dist, c_coment_v, c_servicio, c_iva, c_kilos, c_litros, c_precio, c_cilindro, n_dist) = (self._columns["nota"], self._columns["desc_tipo_v"], self._columns["idfp"], self._columns["vls_c"], self._columns["vls_d"], self._columns["nombre_cliente"], self._columns["venta_f_f"], self._columns["forma_p"], self._columns["desc_dist"], self._columns["coment_v"], self._columns["servicio"], self._columns["iva"], self._columns["kilos"], self._columns["litros"], self._columns["precio"], self._columns["cilindro"], self._columns["n_dist"])

        def _idfp():
            df0 = \
                self.df[
                    ["Fila", c_nota, n_client, desc_tipo_v, c_forma_p, idfp, c_vfinal_f, vls_c, vls_d, c_desc_dist]][
                    (self.df[desc_tipo_v] == "CONTADO") & (self.df[idfp].isnull() == True) & (
                            (self.df[vls_c].isnull() == True) & (self.df[vls_d].isnull() == True))]
            df1 = \
                self.df[
                    ["Fila", c_nota, n_client, desc_tipo_v, c_forma_p, idfp, c_vfinal_f, vls_c, vls_d, c_desc_dist]][
                    (self.df[desc_tipo_v] == "CONTADO") & (self.df[idfp] == "EF") & (
                            (self.df[vls_c].isnull() == False) | (self.df[vls_d].isnull() == False))]
            df2 = \
                self.df[
                    ["Fila", c_nota, n_client, desc_tipo_v, c_forma_p, idfp, c_vfinal_f, vls_c, vls_d, c_desc_dist]][
                    (self.df[desc_tipo_v] == "GAS COMBUSTIBLE") & (self.df[idfp] == "EF")]
            df3 = \
                self.df[
                    ["Fila", c_nota, n_client, desc_tipo_v, c_forma_p, idfp, c_vfinal_f, vls_c, vls_d, c_desc_dist]][
                    (self.df[desc_tipo_v] == "CREDITO") & (self.df[idfp] == "EF")]
            df4 = \
                self.df[
                    ["Fila", c_nota, n_client, desc_tipo_v, c_forma_p, idfp, c_vfinal_f, vls_c, vls_d, c_desc_dist]][
                    (self.df[desc_tipo_v] == "PRODUCTO INCONFORME") & (self.df[idfp].isnull() == False)]
            return pd.concat([df0, df1, df2, df3, df4], axis=0)
            # string = f"{str0}\n\n{str1}\n\n{str2}\n\n{str3}"
            # self.corregir["state"] = "normal"

        def no_nota():
            return self.df[["Fila", c_nota, n_client, desc_tipo_v, c_forma_p, c_desc_dist, c_coment_v]][
                (self.df[c_nota].isnull() == True) & (
                        (self.df[n_client].isnull() == False) | (self.df[c_desc_dist].isnull() == False))]

        def _pd():
            return self.df[["Fila", c_nota, n_client, desc_tipo_v, c_forma_p, c_desc_dist, c_coment_v]][
                (self.df[idfp] == "PD")]

        def cP():
            return self.df[["Fila", c_servicio, c_cilindro, c_iva, c_kilos, c_litros, c_vfinal_f, c_precio, c_nota, n_client, desc_tipo_v, c_forma_p, c_desc_dist, c_coment_v]][((self.df[c_servicio] == "C. PORTATIL") | (self.df[c_servicio] == "C. UNIDAD")) & ((self.df[c_cilindro].isnull() == False) | ((self.df[n_dist] != "0F1") & (self.df[n_dist] != "0F2") & (self.df[n_dist] != "006")))]

        def servicioIncorrecto():
            df = self.df[["Fila", c_nota, n_client, c_servicio, c_cilindro, n_dist, c_desc_dist]]

            def validar(out):
                if (any(out[c_servicio] != "PORTATIL") and any(out[c_servicio].isnull() == False)) and any(out[c_servicio] == "PORTATIL"):
                    e = len(list(filter(lambda c: c == True, ((out[c_servicio] != "PORTATIL") & (out[c_servicio].isnull() == False)))))
                    p = len(list(filter(lambda c: c == True, out[c_servicio] == "PORTATIL")))
                    if e < p:
                        return [True, out[out[c_servicio] == "ESTACIONARIO"]]
                    else:
                        return [True, out[out[c_servicio] == "PORTATIL"]]
                else:
                    return [False]

            dfs = []
            for i in set(df[n_dist][df[n_dist].isnull() == False]):
                sal = validar(df[df[n_dist] == i])
                if sal[0]:
                    dfs.append(sal[1])
            if len(dfs) > 0:
                rst = pd.concat(dfs, axis=0)
            else:
                rst = df[df[c_servicio] == "None"]

            return rst

        def public_client():
            no_client = self._columns["no_client"]
            allowed, expected_type = _public_client_rules()
            clients = self.df[no_client].map(lambda v: _code(v, 7))
            dists = self.df[n_dist].map(lambda v: _code(v, 3))
            is_public = clients.isin(allowed.keys())
            is_wrong = pd.Series(
                [is_pub and dist not in allowed[client] for is_pub, client, dist in zip(is_public, clients, dists)],
                index=self.df.index, dtype=bool
            )
            out = self.df[["Fila", c_nota, no_client, n_client, n_dist, c_desc_dist, desc_tipo_v]][is_wrong].copy()
            out[EXPECTED_TYPE_COLUMN] = clients[is_wrong].map(expected_type)
            return out

        if men == 0:
            return _idfp()
        elif men == 1:
            return no_nota()
        elif men == 2:
            return _pd()
        elif men == 3:
            return cP()
        elif men == 4:
            return servicioIncorrecto()
        else:
            return public_client()
