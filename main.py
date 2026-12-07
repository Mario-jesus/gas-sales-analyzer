# -*- coding: utf-8 -*-
"""
Created on Wed Jul 28 12:54:12 2022

@author: Mario Jesús Arias Hernández
"""
from tkinter import Tk, Menu, messagebox
from tkinter.font import Font
from pandas import DataFrame
from warnings import simplefilter
from random import choice
from datetime import datetime
from os import path
from traceback import format_exception
from dotenv import load_dotenv
from controllers import LoginController, SettingController, AnalyzeVatController, FindErrorsController, ReviewSummaryController, AnalyzePaymentMethodController, AnalyzeInvoicesController, SalesControlController, AnalyzeTypeSaleController, KilosOfSeasonsController, AnalyzeQuantityServicesController
from models import File
from models.types import ThemeLiteralType
from interfaces.base import is_empty_table_interaction

load_dotenv()

# Written next to setting.config; the app is built with --noconsole, so errors are otherwise invisible.
ERROR_LOG = "errores.log"


class Main(Tk):

    __background_color = None
    __text_color = None
    __button_color = None
    __main = None
    __menu_bar = None
    __current_object = None
    __sheet_data = None
    __columns = None
    __current_theme = None
    __ciphered_login_data = None
    __themes: dict[str, dict[str, dict[str, str]]] = {
        'dark_themes': {
            'dark_purple': {
                'background_color': '#2E1A51',
                'text_color': '#FFFFFF',
                'button_color': '#4E2055'
            },
            'dark_blue': {
                'background_color': '#0F0F4A',
                'text_color': '#FFFFFF',
                'button_color': '#0C1546'
            },
            'dark_gray': {
                'background_color': '#363636',
                'text_color': '#FFFFFF',
                'button_color': '#292929'
            },
            'dark_olive': {
                'background_color': '#445626',
                'text_color': '#FFFFFF',
                'button_color': '#2B3618'
            },
            'dark_slate': {
                'background_color': '#183943',
                'text_color': '#FFFFFF',
                'button_color': '#003C3C'
            },
            'dark_red': {
                'background_color': '#500E0E',
                'text_color': '#FFFFFF',
                'button_color': '#6B0C0C'
            }
        },
        'light_themes': {
            'light_blue': {
                'background_color': '#B5DBE5',
                'text_color': '#000000',
                'button_color': '#81C1EC'
            },
            'light_salmon': {
                'background_color': '#F2CCBF',
                'text_color': '#000000',
                'button_color': '#FCA5A5'
            },
            'light_rose': {
                'background_color': '#FFD2FD',
                'text_color': '#000000',
                'button_color': '#FFA5FF'
            },
            'light_yellow': {
                'background_color': '#FFFAC6',
                'text_color': '#000000',
                'button_color': '#FFE98E'
            },
            'light_green': {
                'background_color': '#B1F3CB',
                'text_color': '#000000',
                'button_color': '#74DAAA'
            },
            'light_melon': {
                'background_color': '#EED4A8',
                'text_color': '#000000',
                'button_color': '#FFC18A'
            }
        },
    }

    def __init__(self) -> None:
        super().__init__()
        simplefilter(action='ignore', category=FutureWarning)
        self.title("Gas sales analyzer")
        self.__import_file()
        self.__run_login(active=True)

    def report_callback_exception(self, exc, value, tb) -> None:
        """Called by Tk when a button or menu action fails. Without this the error was only printed
        to a console that does not exist in the built app, and the screen kept the previous result,
        so users could believe there were no errors."""
        if is_empty_table_interaction(tb):
            return
        screen = getattr(getattr(self.__main, "interface", None), "title", None)
        screen = screen if isinstance(screen, str) else "la acción solicitada"
        log_path = path.abspath(ERROR_LOG)
        try:
            with open(log_path, "a", encoding="utf-8") as log:
                log.write(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {screen}\n")
                log.write("".join(format_exception(exc, value, tb)) + "\n")
            where = f"El detalle técnico se guardó en:\n{log_path}"
        except OSError as error:
            where = f"No se pudo guardar el detalle técnico en {log_path}: {error}"
        try:
            self.__main.interface.clear_results()
        except Exception:
            pass  # Reporting the original error matters more than clearing the screen.
        messagebox.showerror(
            "Error",
            f"No se pudo completar '{screen}'.\n"
            "Los resultados se limpiaron para no confundirlos con datos anteriores; "
            "no asumas que no hay errores.\n\n"
            f"{exc.__name__}: {value}\n\n{where}"
        )

    @staticmethod
    def about() -> None:
        messagebox.showinfo("Gas sales analyzer", "Analizador de datos versión: 2.5.14")

    @staticmethod
    def leave_notice() -> None:
        messagebox.showinfo(
            "Licencia",
            "Este software está licenciado bajo la Licencia MIT.\n\nPuedes usarlo, copiarlo, modificarlo y distribuirlo libremente, siempre y cuando conserves el aviso de copyright y la licencia.\n\nPara más detalles consulta el archivo LICENSE incluido en el proyecto."
        )

    @staticmethod
    def author() -> None:
        messagebox.showwarning("Autor", "Mario Jesús Arias Hernández")

    def __import_file(self) -> None:
        file = File()
        # Obtener credenciales cifradas guardadas
        self.__ciphered_login_data = file.get_data("ciphered_login_data")
        # Obtener columnas y datos de la hoja
        self.__sheet_data = file.get_data("sheet_data")
        self.__columns = file.get_data("columns")
        # Obtener tema
        self.__current_theme: str = file.get_data("theme")
        theme = self.__create_theme()
        self.__background_color = theme.get("background_color")
        self.__text_color = theme.get("text_color")
        self.__button_color = theme.get("button_color")

    def __create_theme(self) -> dict[str, str]:
        if self.__current_theme in self.__themes.get("dark_themes"):
            return self.__themes.get("dark_themes").get(self.__current_theme)
        elif self.__current_theme in self.__themes.get("light_themes"):
            return self.__themes.get("light_themes").get(self.__current_theme)
        elif self.__current_theme == "random_dark_themes":
            return self.__themes.get("dark_themes").get(choice(list(self.__themes.get("dark_themes").keys())))
        elif self.__current_theme == "random_light_themes":
            return self.__themes.get("light_themes").get(choice(list(self.__themes.get("light_themes").keys())))
        else:
            return choice((
                self.__themes.get("dark_themes").get(choice(list(self.__themes.get("dark_themes").keys()))),
                self.__themes.get("light_themes").get(choice(list(self.__themes.get("light_themes").keys())))
            ))

    def __get_theme(self) -> (dict[str, str] | None):
        if not self.__background_color and not self.__text_color and not self.__button_color:
            return None
        return {
            "background_color": self.__background_color,
            "text_color": self.__text_color,
            "button_color": self.__button_color
        }

    def __set_theme(self, theme: ThemeLiteralType | None = None) -> None:
        self.__current_theme = theme
        theme_data = self.__create_theme()
        self.__background_color = theme_data.get("background_color")
        self.__text_color = theme_data.get("text_color")
        self.__button_color = theme_data.get("button_color")
        File().set_data({'theme': theme})
        # Reiniciar objeto actual
        self.__run_object(self.__current_object)

    def __run_login(self, active: bool = True) -> None:
        if active:
            login = LoginController(
                self,
                self.__get_theme(),
                self.__ciphered_login_data
            )
            login.bind_method(lambda: self.__run_object(SettingController))
        else:
            self.__run_object(SettingController)

    def __run_object(self, obj: object) -> None:
        self.__current_object = obj
        dataframe = self.__main.df if hasattr(self.__main, "df") and isinstance(self.__main.df, DataFrame) else None
        if self.__main and self.__menu_bar:
            self.__main.destroy()
            self.__menu_bar.destroy()
        # Read the configuration on every screen change so columns and sheet saved in
        # "Configuración" apply right away instead of after restarting the app.
        config = File()
        self.__columns = config.get_data("columns")
        self.__sheet_data = config.get_data("sheet_data")
        if obj is SettingController:
            self.__main = obj(
                self,
                self.__get_theme(),
                self.__columns,
                self.__sheet_data,
                dataframe
            )
        else:
            self.__main = obj(
                self,
                self.__get_theme(),
                self.__columns,
                dataframe
            )
        self.__create_menubar()

    def __exit(self):
        if messagebox.askokcancel("Salir", "¿Deseas salir de la aplicasión?"):
            self.destroy()

    def __create_menubar(self):
        self.__menu_bar = Menu(self, bg=self.__button_color, fg=self.__text_color, font=Font(family="Arial", size=12))
        self.config(menu=self.__menu_bar)

        menu_file = Menu(self.__menu_bar, tearoff=0, bg=self.__background_color, fg=self.__text_color, font=Font(family="Arial", size=12))
        self.__menu_bar.add_cascade(label="Archivo", menu=menu_file)
        if hasattr(self.__main, "open") and hasattr(self.__main, "update"):
            menu_file.add_command(label="Abrir", command=self.__main.open)
            menu_file.add_command(label="Actualizar", command=self.__main.update)
            menu_file.add_separator()
        menu_file.add_command(label="Configuración", command=lambda: self.__run_object(SettingController))
        menu_file.add_separator()
        menu_file.add_command(label="Salir", command=self.__exit)

        menu_tools = Menu(self.__menu_bar, tearoff=0, bg=self.__background_color, fg=self.__text_color, font=Font(family="Arial", size=12))
        self.__menu_bar.add_cascade(label="Herramientas", menu=menu_tools)
        menu_tools.add_command(label="Resumen de revisiones", command=lambda: self.__run_object(ReviewSummaryController))
        menu_tools.add_separator()
        menu_tools.add_command(label="Analizar IVA", command=lambda: self.__run_object(AnalyzeVatController))
        menu_tools.add_command(label="Analizar errores", command=lambda: self.__run_object(FindErrorsController))
        menu_tools.add_command(label="Forma de pago", command=lambda: self.__run_object(AnalyzePaymentMethodController))
        menu_tools.add_command(label="Analizar facturas", command=lambda: self.__run_object(AnalyzeInvoicesController))
        menu_tools.add_command(label="Analizar servicios", command=lambda: self.__run_object(AnalyzeQuantityServicesController))
        menu_tools.add_command(label="Control de ventas", command=lambda: self.__run_object(SalesControlController))
        menu_tools.add_command(label="Analizar ventas", command=lambda: self.__run_object(AnalyzeTypeSaleController))
        menu_tools.add_command(label="Kilos de estaciones", command=lambda: self.__run_object(KilosOfSeasonsController))

        menu_theme = Menu(self.__menu_bar, tearoff=0, bg=self.__background_color, fg=self.__text_color, font=Font(family="Arial", size=12))
        self.__menu_bar.add_cascade(label="Temas", menu=menu_theme)
        menu_theme.add_command(label="TEMAS AL AZAR", command=lambda: self.__set_theme())
        menu_theme.add_separator()
        menu_theme.add_command(label="OSCURO AL AZAR", command=lambda: self.__set_theme("random_dark_themes"))
        menu_theme.add_command(label="Purpura oscuro", command=lambda: self.__set_theme("dark_purple"))
        menu_theme.add_command(label="Azul oscuro", command=lambda: self.__set_theme("dark_blue"))
        menu_theme.add_command(label="Gris oscuro", command=lambda: self.__set_theme("dark_gray"))
        menu_theme.add_command(label="Olivo oscuro", command=lambda: self.__set_theme("dark_olive"))
        menu_theme.add_command(label="Pizarra oscuro", command=lambda: self.__set_theme("dark_slate"))
        menu_theme.add_command(label="Rojo oscuro", command=lambda: self.__set_theme("dark_red"))
        menu_theme.add_separator()
        menu_theme.add_command(label="CLARO AL AZAR", command=lambda: self.__set_theme("random_light_themes"))
        menu_theme.add_command(label="Azul claro", command=lambda: self.__set_theme("light_blue"))
        menu_theme.add_command(label="Salmon claro", command=lambda: self.__set_theme("light_salmon"))
        menu_theme.add_command(label="Rosa claro", command=lambda: self.__set_theme("light_rose"))
        menu_theme.add_command(label="Amarillo claro", command=lambda: self.__set_theme("light_yellow"))
        menu_theme.add_command(label="Verde claro", command=lambda: self.__set_theme("light_green"))
        menu_theme.add_command(label="Melon claro", command=lambda: self.__set_theme("light_melon"))

        menu_about = Menu(self.__menu_bar, tearoff=0, bg=self.__background_color, fg=self.__text_color, font=Font(family="Arial", size=12))
        self.__menu_bar.add_cascade(label="Acerca de", menu=menu_about)
        menu_about.add_command(label="Licencia", command=self.leave_notice)
        menu_about.add_command(label="Acerca de", command=self.about)
        menu_about.add_command(label="Autor", command=self.author)


if __name__ == "__main__":
    app = Main()
    app.mainloop()
