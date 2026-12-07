# -*- coding: utf-8 -*-
from typing import Literal, Optional
from tkinter import Tk, Frame, Label, Button, Entry, Event
from tkinter.font import Font
from tkinter.ttk import Combobox
from math import isnan
from traceback import walk_tb
from pandastable import Table, TableModel
from pandas import DataFrame


class SafeTableModel(TableModel):
    """pandastable sizes columns from the longest text in each one. With pandas 3 empty cells stay
    NaN when converted to text, so that length comes back as a float and Table.show() crashes
    ('numpy.float64' object cannot be interpreted as an integer). Always return an int."""

    def getlongestEntry(self, colindex, n=500):
        longest = super().getlongestEntry(colindex, n)
        return 1 if longest is None or isnan(longest) else int(longest)


def is_empty_table_interaction(tb) -> bool:
    """True when an error was raised by pandastable while the user clicked, scrolled or used the keyboard
    on a table without rows or columns (e.g. after "Limpiar" or an empty summary). pandastable does not
    guard those cases; there is nothing to select, so the error is harmless and must not alarm users."""
    for frame, _ in walk_tb(tb):
        widget = frame.f_locals.get("self")
        table = widget if isinstance(widget, Table) else getattr(widget, "table", None)
        if isinstance(table, Table) and frame.f_code.co_name.startswith("handle_"):
            return table.model.df.empty
    return False


def create_table(master, dataframe: DataFrame) -> Table:
    return Table(master, model=SafeTableModel(dataframe=dataframe), showtoolbar=False, showstatusbar=True, editable=False)


class Base(Frame):

    def __init__(self, master, theme: dict, title: str = "Title", geometry: str = "900x600") -> None:
        self.__background_color = theme.get("background_color")
        self.__text_color = theme.get("text_color")
        self.__button_color = theme.get("button_color")
        super().__init__(master, bg=self.__background_color)
        master.geometry(geometry)
        self.pack(fill="both", expand=True)
        self.title = title
        self._create_widgets()

    def activate_analyze(self, active: bool):
        self.analyze["state"] = "normal" if active else "disabled"

    def _reset(self):
        self.table0 = create_table(self.fr_table0, DataFrame())
        self.table0.show()

    def clear_results(self) -> None:
        """Remove the results shown (tables and totals) but not what the user typed.
        Used when an action fails, so a previous result is never mistaken for the new one."""
        Base._reset(self)

    def showDataFrame(self, dataframe):
        self.table0 = create_table(self.fr_table0, dataframe)
        self.table0.show()
        self.table0.redraw()

    def buttons(self, master, padx: int = 40, pady: int = 0, side: str =  "right") -> None:
        def on_enter(event: Event):
            event.widget["background"] = "#1E90FF" # Dodger Blue
            event.widget["foreground"] = "#FFFFFF"

        def on_leave(event: Event):
            event.widget["background"] = self.__button_color
            event.widget["foreground"] = self.__text_color

        btn = Frame(master, bg=self.__background_color)
        btn.pack(side=side, padx=padx, pady=pady)
        self.analyze = Button(btn, text="Analizar", bg=self.__button_color, fg=self.__text_color, state="disabled", cursor="hand2", font=Font(family="Arial", size=12))
        self.analyze.grid(row=0, column=0, padx=10)
        self.analyze.bind("<Enter>", on_enter)
        self.analyze.bind("<Leave>", on_leave)
        clean = Button(btn, text="Limpiar", command=self._reset, bg=self.__button_color, fg=self.__text_color, cursor="hand2", font=Font(family="Arial", size=12))
        clean.grid(row=0, column=1, padx=10)
        clean.bind("<Enter>", on_enter)
        clean.bind("<Leave>", on_leave)

    def create_combobox(
            self, master, name: str, options: list, width: int = 10, padx: int = 20,
            pady: int = 0, side: str = "left"
        ):
        setattr(self, name, Combobox(master, width=width, values=options, state="readonly", background="#FFFFFF", font=Font(family="Arial", size=12)))
        exec(f'self.{name}.pack(side=side, padx=padx, pady=pady)\nself.{name}.current(0)')

    def create_entry(
            self, master, name: str, text: str, width_entry: int = 10,
            child_side: str = "left", child_padx: int = 5, child_pady: int = 0,
            self_side: str = "left", self_padx: int = 0, self_pady: int = 0
        ) -> None:
        background_color = self.__background_color
        text_color = self.__text_color
        exec("\n".join([
            f'fr_{name} = Frame(master, bg=background_color)',
            f'fr_{name}.pack(side=self_side, padx=self_padx, pady=self_pady)',
            f'Label(fr_{name}, text=text, font=Font(family="Arial", size=16), bg=background_color, fg=text_color).pack(side=child_side, padx=child_padx, pady=child_pady)',
            f'self.{name} = Entry(fr_{name}, width=width_entry, justify="center", font=Font(family="Arial", size=12))',
            f'self.{name}.pack(side=child_side, padx=child_padx, pady=child_pady)'
        ]))

    def create_sale_control_frame(
            self, master, name: str, relief: Literal['ridge', 'groove'],
            title: Optional[str] = None, options: Optional[list[str]] = None
        ):
        background_color = self.__background_color
        text_color = self.__text_color
        # Crear el marco para las entradas inicial y final del control de venta
        exec("\n".join([
            f'fr_{name} = Frame(master, bg=background_color, border=1, relief=relief)',
            f'fr_{name}.pack(side="left", padx=20)',
            # Marco del combo box opcion o del titulo
            'if options:',
            f'   self.create_combobox(fr_{name}, f"cmb_{name}", options, 15, pady=5, side="top")',
            'elif title:',
            f'   Label(fr_{name}, text="Folios", font=Font(family="Arial", size=16), bg=background_color, fg=text_color).pack(pady=5)',
            'else:',
            '   raise ValueError("Options or title is not valid.")',
            # Marco para acomodar los widgets inicial
            f'self.create_entry(fr_{name}, f"initial_{name}", "Inicial", child_side="top", child_padx=10, child_pady=5)',
            # Marco para acomodar los widgets final
            f'self.create_entry(fr_{name}, "final_{name}", "Final", child_side="top", child_padx=10, child_pady=5)'
        ]))

    def row0(self):
        arial_30 = Font(family="Arial", size=30)
        Label(self, text=self.title, font=arial_30, bg=self.__background_color, fg=self.__text_color).pack(pady=10)

    def row1(self):
        self.fr_row1 = Frame(self, bg=self.__background_color)
        self.fr_row1.pack(pady=0)
        self.buttons(self.fr_row1, 10)
        # -------- Ejemplos ---------
        #self.create_combobox(self.fr_row1, "cmb1", ["IVA al 8", "IVA al 16"])
        #self.create_entry(self.fr_row1, "precioVnt", "Precio Venta:", self_padx=40)
        #self.create_sale_control_frame(self.fr_row1, "entry", "ridge",options=["IVA al 8", "IVA al 16"])

    def row2(self):
        self.display = Frame(self, bg=self.__background_color)
        self.display.pack(fill="both", expand=True, padx=40, pady=20)
        self.fr_table0 = Frame(self.display, bg=self.__background_color)
        self.fr_table0.pack(fill="both", expand=True, padx=10, side="left")
        self.table0 = create_table(self.fr_table0, DataFrame())
        self.table0.show()

    def row3(self):
        self.fr_row3 = Frame(self, bg=self.__background_color)
        self.fr_row3.pack(pady=(0, 20))

    def _create_widgets(self):
        self.row0()
        self.row1()
        self.row2()
        self.row3()


if __name__ == "__main__":
    root = Tk()
    app = Base(root)
    app.mainloop()
