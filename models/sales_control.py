# -*- coding: utf-8 -*-
from pandas import DataFrame, pivot_table, to_numeric, concat
from numpy import nan, round
from typing import Literal
from .types import SalesControlType, SalesControlDataType, DataFrameType


class SalesControlModel:

    def __init__(self, columns: DataFrameType, dataframe: DataFrame) -> None:
        self.__cols = columns
        self.df = dataframe

    def analyze_sales_control(self, type_amount: int, current_control: int, n_dist: str, initial_totalizer: str, final_totalizer: str, initial_folio: str, final_folio: str) -> SalesControlDataType:
        df1 = self.output1((type_amount, current_control), n_dist, initial_folio, final_folio)
        df2, sales_data = self.output2(
            (type_amount, current_control), n_dist, initial_folio, final_folio, initial_totalizer, final_totalizer
        )
        return {"df1": df1, "df2": df2, "sales_data": sales_data}

    def get_vat_prices(self, df: DataFrame, vat: Literal['8', '16'] | None = None):
        a = list(df.groupby([self.__cols['iva'], self.__cols['precio']])[self.__cols['precio']].count().to_dict())
        if vat == "8":
            iva_precios = dict([(8, [a[x][1] for x in range(len(a)) if a[x][0] == 8])])
        elif vat == "16":
            iva_precios = dict([(16, [a[x][1] for x in range(len(a)) if a[x][0] == 16])])
        else:
            iva_precios = dict([(8, [a[x][1] for x in range(len(a)) if a[x][0] == 8]), (16, [a[x][1] for x in range(len(a)) if a[x][0] == 16])])
        return iva_precios

    def _data_frame(self, opc: tuple, n_dist: str, inicial_folio: str, final_folio: str, ivaPrecios: bool = False):
        # Obtener los nombres de cada columna
        c_vfinal_f, c_n_dist, desc_tipo_v, c_kilos, c_litros, c_iva, c_precio, c_desc, vls_c, n_nota, c_servicio = self.__cols["venta_f_f"], self.__cols["n_dist"], self.__cols["desc_tipo_v"], self.__cols["kilos"], self.__cols["litros"], self.__cols["iva"], self.__cols["precio"], self.__cols["descuento"], self.__cols["vls_c"], self.__cols["nota"], self.__cols['servicio']

        # Convertir la columna n_notas de string a enteros
        df = self.df.copy()
        df[n_nota] = to_numeric(df[n_nota], errors="coerce")
        #df[n_nota].fillna(0, inplace=True) <------- Deprecated ---
        df.fillna({n_nota: 0}, inplace=True)
        df[n_nota] = df[n_nota].astype(int)

        # Filtrar los datos para tener los de un solo distribuidor
        if inicial_folio != "" and final_folio != "":
            df2 = df[[desc_tipo_v, c_servicio, c_iva, c_precio, c_kilos, c_litros, c_vfinal_f, c_desc, vls_c]][(df[c_n_dist] == n_dist) & ((df[n_nota] >= int(inicial_folio)) & (df[n_nota] <= int(final_folio)))]
        elif inicial_folio != "" and final_folio == "":
            df2 = df[[desc_tipo_v, c_servicio, c_iva, c_precio, c_kilos, c_litros, c_vfinal_f, c_desc, vls_c]][(df[c_n_dist] == n_dist) & (df[n_nota] == int(inicial_folio))]
        else:
            df2 = df[[desc_tipo_v, c_servicio, c_iva, c_precio, c_kilos, c_litros, c_vfinal_f, c_desc, vls_c]][df[c_n_dist] == n_dist]

        # Renombrar las columnas para tener el orden deseado en la tabla dinamica
        df2.rename(columns={c_litros: "1-Litros"}, inplace=True)
        df2.rename(columns={c_kilos: "2-Kilos"}, inplace=True)
        df2.rename(columns={c_vfinal_f: "3-Importe"}, inplace=True)
        c_litros, c_kilos, c_vfinal_f = "1-Litros", "2-Kilos", "3-Importe"

        # -------------Extraer los precios de los ivas-------------
        vat = None if opc[1] == 0 else "8" if opc[1] == 1 else "16"
        iva_precios = self.get_vat_prices(df2, vat)
        if ivaPrecios:  # Retornar solo los ivas en caso de que la condicion ivaPrecios sea verdadera
            return iva_precios

        # --------------------Venta a credito----------------------
        if opc[0] == 1:
            # Crear el DataFrame credito filtrando los datos de ventas de credito y ordenar en un formato deseado
            dfcredito = df2[[desc_tipo_v, c_servicio, c_iva, c_precio, c_litros, c_kilos, c_vfinal_f]][df2[desc_tipo_v] == "CREDITO"]
            dfcredito[desc_tipo_v] = "1-CREDITO"
            if dfcredito.empty:  # En caso de que no haya datos de ventas a credito converdir el DataFrame vacio a unos sin datos
                data = [["1-CREDITO", nan, nan, nan, nan, nan]]
                dfcredito = DataFrame(data, columns=[desc_tipo_v, c_iva, c_precio, c_litros, c_kilos, c_vfinal_f])

        else:
            data = []
            for iva, precios in iva_precios.items():
                for precio in precios:
                    importe = round(df2[c_vfinal_f][(df2[desc_tipo_v] == "CREDITO") & (df2[c_iva] == iva)].sum(), 2)
                    litros = round((importe / precio), 2)
                    kilos = round((litros * 0.54), 2)
                    data.append(["1-CREDITO", iva, precio, litros, kilos, importe])
            dfcredito = DataFrame(data, columns=[desc_tipo_v, c_iva, c_precio, c_litros, c_kilos, c_vfinal_f])
        # dfcredito["Index"] = 1#Enumerar el data frame para que la tabla dinamica tenga el orden deseado

        # --------------------Bonificaciones-----------------------
        data = []
        for iva, precios in iva_precios.items():  # Iterar en los precios de los ivas
            # Hacer las operaciones en cada precio
            for precio in precios:
                importe = round((df2[c_desc][df2[c_iva] == iva].sum()), 2)  # Obtener el importe sumando la columna descuento del iva indicado
                litros = round((importe / precio), 2)  # Obtener el litro dividiendo el importe entre el precio de venta indicado
                kilos = round((litros * 0.54), 2)  # Obtener el kilo multiplicando el litro por la constante factor
                data.append(["2-BONIFICACIONES", iva, precio, litros, kilos, importe])  # Guardar los datos con un formato ordenado en una lista
        # Crear el DataFrame correspondiente a bonificaciones con el formato deseado
        dfbnfcs = DataFrame(data, columns=[desc_tipo_v, c_iva, c_precio, c_litros, c_kilos, c_vfinal_f])

        # ------------------------Otros----------------------------
        # Obtener el importe de "otros" sumando la columna vales de cortesia y gas combustible
        importe = round(
            (
                df2[vls_c][
                    (df2[vls_c].isnull() != True) &
                    (df2[c_servicio] != "ESTACIONARIO")
                ].sum() +
                df2[c_vfinal_f][
                    (df2[desc_tipo_v] == "GAS COMBUSTIBLE") &
                    (df2[c_servicio] != "ESTACIONARIO")
                ].sum()
            ),
            2
        )
        data = []
        for iva, precios in iva_precios.items():  # Iterar en los precios de los ivas
            for precio in precios:  # Hacer las operaciones en cada precio
                litros = round((importe / precio), 2)  # Obtener el litro dividiendo el importe entre el precio de venta indicado
                kilos = round((litros * 0.54), 2)  # Obtener el kilo multiplicando el litro por la constante factor
                data.append(["3-OTROS", iva, precio, litros, kilos, importe]) # Guardar los datos con un formato ordenado en una lista
        # Obtener el valor a precio de venta de los kilos e importe a partir de los litros
        vat = None if opc[1] == 0 else "8" if opc[1] == 1 else "16"
        iva_precios2 = self.get_vat_prices(
            df2[
                ((df2[desc_tipo_v] == "GAS COMBUSTIBLE") & (df2[c_servicio] == "ESTACIONARIO")) |
                ((df2[vls_c].isnull() != True) & (df2[c_servicio] == "ESTACIONARIO"))
            ],
            vat
        )
        litros = df2[c_litros][
            (df2[desc_tipo_v] == "GAS COMBUSTIBLE") & (df2[c_servicio] == "ESTACIONARIO") |
            ((df2[vls_c].isnull() != True) & (df2[c_servicio] == "ESTACIONARIO"))
        ].sum()
        for iva, precios in iva_precios2.items():  # Iterar en los precios de los ivas
            for precio in precios:  # Hacer las operaciones en cada precio
                kilos = round((litros * 0.54), 2)
                importe = round((litros * precio), 2)
                data.append(["3-OTROS", iva, precio, litros, kilos, importe]) # Guardar los datos con un formato ordenado en una lista
        # Crear el DataFrame correspondiente a "otros" con el formato deseado
        dfotros = DataFrame(data, columns=[desc_tipo_v, c_iva, c_precio, c_litros, c_kilos, c_vfinal_f])

        # ----------------------Venta de contado--------------------
        if opc[0] == 1:
            # Crear el DataFrame contado filtrando los datos de ventas de contado y que no tome encuenta los vales de cortesia y ordenar en un formato deseado
            dfcontado = df2[[desc_tipo_v, c_servicio, c_iva, c_precio, c_litros, c_kilos, c_vfinal_f]][(df2[desc_tipo_v] == "CONTADO") & (df2[vls_c].isnull() == True)]
            dfcontado[desc_tipo_v] = "4-CONTADO"
            if dfcontado.empty:  # En caso de que no haya datos de ventas de contado converdir el DataFrame vacio a unos sin datos
                data = [["4-CONTADO", nan, nan, nan, nan, nan]]
                dfcontado = DataFrame(data, columns=[desc_tipo_v, c_iva, c_precio, c_litros, c_kilos, c_vfinal_f])

        else:
            data = []
            for iva, precios in iva_precios.items():
                for precio in precios:
                    importe = round(df2[c_vfinal_f][(df2[desc_tipo_v] == "CONTADO") & (df2[vls_c].isnull() == True) & (
                            df2[c_iva] == iva)].sum(), 2)
                    litros = round((importe / precio), 2)
                    kilos = round((litros * 0.54), 2)
                    data.append(["4-CONTADO", iva, precio, litros, kilos, importe])
            dfcontado = DataFrame(data, columns=[desc_tipo_v, c_iva, c_precio, c_litros, c_kilos, c_vfinal_f])

        # ----------------------DataFrame final---------------------
        # Unir todos los DataFrame anteriores a uno solo y retornarlo
        dftotal = concat([dfcredito, dfbnfcs, dfotros, dfcontado], ignore_index=True)
        return dftotal

    def output1(self, men: tuple, n_dist: str, initial_folio: str, final_folio: str) -> DataFrame: # Funcion para la pantalla 1
        # Obtener el nombre de las columnas a utilizar
        desc_tipo_v, c_precio = self.__cols["desc_tipo_v"], self.__cols["precio"]
        c_litros, c_kilos, c_vfinal_f = "1-Litros", "2-Kilos", "3-Importe"
        df = self._data_frame(men, n_dist, initial_folio, final_folio)  # Obtener el DataFrame
        # Crear la tabla dinamica
        out = pivot_table(data=df, index=[desc_tipo_v], values=[c_litros, c_kilos, c_vfinal_f], aggfunc="sum", margins=True, margins_name='Total')
        out = out.reset_index()
        out = round(out, decimals=2)  # Redondear los decimales de todas las columnas a 2 digitos
        # Dar formato de miles a las columnas Litros, Kilos, Importe
        out[c_litros], out[c_kilos], out[c_vfinal_f] = out[c_litros].map("{:,.2f}".format), out[c_kilos].map(
            "{:,.2f}".format), out[c_vfinal_f].map("{:,.2f}".format)
        # Imprimir los datos en la pantalla 1
        return out

    def output2(self, men: tuple, n_dist, initial_folio, final_folio, initial_totalizer: str, final_totalizer: str) -> tuple[DataFrame, SalesControlType]:  # Funcion para la pantalla 2
        #self.output1(men, n_dist, initial_folio, final_folio)  # imprimir los datos de la pantalla 1
        # Obtener los nombres de las columnas a utilizar
        c_iva, c_precio = self.__cols["iva"], self.__cols["precio"]
        c_litros, c_kilos, c_vfinal_f = "1-Litros", "2-Kilos", "3-Importe"
        df = self._data_frame(men, n_dist, initial_folio, final_folio)  # Obtener el DataFrame

        # -------------------Control n%---------------------
        # Obtener los datos al n%
        iva_precios = self._data_frame(men, n_dist, initial_folio, final_folio, ivaPrecios=True)  # Extraer los precios de los ivas
        iva = 8 if men[1] == 0 or men[1] == 1 else 16
        try:
            _precio = iva_precios[iva][0]  # Usar el precio del iva al n%
            # Obtener el litro usando los valores de las entradas restandole al valor final el inicial y los litros al m%
            if men[1] == 0:
                _litros = round(float(final_totalizer) - float(initial_totalizer) - df[c_litros][df[c_iva] == 16].sum(), 2)
            else:
                _litros = round(float(final_totalizer) - float(initial_totalizer), 2)
            _kilos = round(_litros * 0.54, 2)  # Obtener el kilo multiplicando el litro por la constante factor
            _importe = round(_litros * _precio, 2)  # Obtener el importe multiplicando el litro por el precio
        except IndexError:
            _precio = 0
            _litros = 0
            _kilos = 0
            _importe = 0

        # Crear la tabla dinamica
        df2 = pivot_table(data=df, index=[c_iva, c_precio], values=[c_litros, c_kilos, c_vfinal_f], aggfunc="sum", margins=False, margins_name='Total')
        df2 = df2.reset_index()
        df2.drop(df2[df2[c_iva] == iva].index, inplace=True)  # Eliminar el iva al n% de los datos para poner el de comprobacion
        # Crear el DataFrame al n% y unirlo al df2
        data = [[iva, _precio, _litros, _kilos, _importe]]
        dfcontrol_n = DataFrame(data, columns=[c_iva, c_precio, c_litros, c_kilos, c_vfinal_f])
        df2 = concat([df2, dfcontrol_n], ignore_index=True)

        # Imprimir las comprobaciones de los datos en las entradas deseadas
        tlitros = round(df2[c_litros].sum() - df[c_litros].sum(), 2)
        tkilos = round(df2[c_kilos].sum() - df[c_kilos].sum(), 2)
        timporte = round(df2[c_vfinal_f].sum() - df[c_vfinal_f].sum(), 2)
        sales_data: SalesControlType = {"liters": tlitros, "kilos": tkilos, "amount": timporte}

        # ---------------------Salida------------------------
        # Crear la tabla dinamica
        out = pivot_table(data=df2, index=[c_iva, c_precio], values=[c_litros, c_kilos, c_vfinal_f], aggfunc="sum", margins=True, margins_name='Total')
        out = out.reset_index()
        out = round(out, decimals=2)  # Redondear los datos de la columnas a 2 digitos
        # Dar formato de miles a las columnas Litros, Kilos, Importe
        out[c_litros], out[c_kilos], out[c_vfinal_f] = out[c_litros].map("{:,.2f}".format), out[c_kilos].map(
            "{:,.2f}".format), out[c_vfinal_f].map("{:,.2f}".format)
        # Imprimir los datos en la pantalla 2
        return out, sales_data
