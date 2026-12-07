# -*- coding: utf-8 -*-
from tkinter import Tk, Frame, Label, Button, Entry, Event, messagebox
from tkinter.font import Font
from models.sale_prices import SALE_PRICE_LABELS


class SettingInterface(Frame):

    __entries = (
        'nota', 'desc_dist', 'precio', 'venta_f_f', 'coment_v', 'desc_tipo_v', 'idfp',
        'vls_c', 'vls_d', 'nombre_cliente', 'forma_p', 'iva', 'kilos', 'litros',
        'n_dist', 'descuento', 'no_client', 'id_bom', 'servicio', 'cilindro'
    )

    def __init__(self, master, theme: dict) -> None:
        self.__background_color = theme.get("background_color")
        self.__text_color = theme.get("text_color")
        self.__button_color = theme.get("button_color")
        super().__init__(master, bg=self.__background_color)
        self.pack(fill="both", expand=True)
        master.geometry("950x580")
        self.__create_widgets()

    def get_sheet_data(self) -> dict[str, (str | int)]:
        return {
            "sheet_name": self.sheet_name.get(),
            "start_header": int(self.start_header.get())
        }

    def get_entries_data(self) -> dict[str, str]:
        return {entry: getattr(self, f"c_{entry}").get() for entry in self.__entries}

    def set_sheet_data(self, sheet_data: dict[str, str]) -> None:
        self.sheet_name.insert(0, sheet_data.get("sheet_name", ""))
        self.start_header.insert(0, sheet_data.get("start_header", ""))

    def set_entries_data(self, entries: dict[str, str]) -> None:
        for entry in self.__entries:
            getattr(self, f"c_{entry}").insert(0, entries.get(entry, ""))

    def get_sale_prices(self) -> dict[str, str]:
        return {key: getattr(self, f"sale_price_{key}").get() for key in SALE_PRICE_LABELS}

    def set_sale_prices(self, prices: dict) -> None:
        for key in SALE_PRICE_LABELS:
            entry = getattr(self, f"sale_price_{key}")
            entry.delete(0, "end")
            value = prices.get(key)
            entry.insert(0, "" if value is None else str(value))

    def show_error(self, message: str) -> None:
        messagebox.showerror("Configuración", message)

    def set_sheet_name_status(self, status: bool) -> None:
        text, fg = ("✔", "#00ff00") if status else ("✘", "#ff0000")
        getattr(self, f"status_sheet_name").config(text=text, fg=fg)

    def set_entries_status(self, entries: dict[str, bool]) -> None:
        for entry in self.__entries:
            text, fg = ("✔", "#00ff00") if entries.get(entry, False) else ("✘", "#ff0000")
            getattr(self, f"status_{entry}").config(text=text, fg=fg)

    def __create_entry(self, master, name: str, font: Font, row: int, columns: tuple, column_name: str) -> None:
        background_color = self.__background_color
        text_color = self.__text_color
        exec("\n".join([
            'Label(master, text=f"Columna \'{column_name}\':", font=font, bg=background_color, fg=text_color).grid(row=row, column=columns[0], padx=10, pady=3, sticky="w")',
            f'self.c_{name} = Entry(master, width=25, justify="left", font=font)',
            f'self.c_{name}.grid(row=row, column=columns[1], padx=10, pady=3, sticky="w")',
            f'self.status_{name} = Label(master, font=font, bg=background_color, fg=text_color)',
            f'self.status_{name}.grid(row=row, column=columns[2], pady=3, sticky="w")'
        ]))

    def __on_enter(self, event: Event) -> None:
        event.widget["background"] = "#1E90FF" # Dodger Blue
        event.widget["foreground"] = "#FFFFFF"

    def __on_leave(self, event: Event) -> None:
        event.widget["background"] = self.__button_color
        event.widget["foreground"] = self.__text_color

    def __create_widgets(self) -> None:
        # ----------------- Marco de los widgets -----------------
        widgets = Frame(self, bg=self.__background_color)
        widgets.pack(expand=True)

        # ----------------- Titulo -----------------
        Label(widgets, text="Configuracón", font=Font(family="Arial", size=30), bg=self.__background_color, fg=self.__text_color).pack(pady=(5, 10))

        # ----------------- Marco del encabezado -----------------
        fr_head = Frame(widgets, bg=self.__background_color)
        fr_head.pack(pady=(5, 30))

        # ----------------- Nombre de la hoja -----------------
        arial_12 = Font(family="Arial", size=12)
        Label(fr_head, text="Nombre de la hoja: ", font=arial_12, bg=self.__background_color, fg=self.__text_color).pack(side="left", padx=10, pady=10)
        self.sheet_name = Entry(fr_head, width=20, justify="left", font=arial_12)
        self.sheet_name.pack(side="left", padx=5, pady=10)
        self.status_sheet_name = Label(fr_head, font=arial_12, bg=self.__background_color, fg=self.__text_color)
        self.status_sheet_name.pack(side="left", padx=5, pady=10)

        # ----------------- Inicio de encabezados -----------------
        Label(fr_head, text="Inicio de encabezados: ", font=arial_12, bg=self.__background_color, fg=self.__text_color).pack(side="left", padx=5, pady=10)
        self.start_header = Entry(fr_head, width=5, justify="left", font=arial_12)
        self.start_header.pack(side="left", padx=5, pady=10)

        # ----------------- Actualizar -----------------
        self.btn_update = Button(fr_head, text="Actualizar", bg=self.__button_color, fg=self.__text_color, cursor="hand2", font=arial_12)
        self.btn_update.pack(side="left", ipadx=5, padx=20)
        self.btn_update.bind("<Enter>", self.__on_enter)
        self.btn_update.bind("<Leave>", self.__on_leave)

        # ----------------- Precios de venta (opcional) -----------------
        fr_prices = Frame(widgets, bg=self.__background_color)
        fr_prices.pack(pady=(0, 20))
        Label(fr_prices, text="Precios de venta:", font=arial_12, bg=self.__background_color, fg=self.__text_color).pack(side="left", padx=10)
        for key, label in SALE_PRICE_LABELS.items():
            Label(fr_prices, text=f"{label}:", font=arial_12, bg=self.__background_color, fg=self.__text_color).pack(side="left", padx=(10, 5))
            entry = Entry(fr_prices, width=6, justify="center", font=arial_12)
            entry.pack(side="left")
            setattr(self, f"sale_price_{key}", entry)

        # ----------------- Marco de las entradas -----------------
        fr_content = Frame(widgets, bg=self.__background_color)
        fr_content.pack(padx=15)

        # ----------------- Entradas -----------------
        for i, entry in enumerate(self.__entries):
            columns = (0, 1, 2) if i % 2 != 0 else (3, 4, 5)
            self.__create_entry(fr_content, entry, arial_12, i // 2, columns, " ".join(entry.split("_")))


if __name__ == "__main__":
    root = Tk()
    app = SettingInterface(root, {
        'background_color': '#fff',
        'text_color': '#000',
        'button_color': '#aaa'
    })
    app.mainloop()
