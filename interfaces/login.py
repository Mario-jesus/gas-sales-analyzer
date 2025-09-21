# -*- coding: utf-8 -*-
from tkinter import Tk, Frame, Label, Button, Entry, messagebox, Event
from tkinter.font import Font


class LoginInterface(Frame):

    __main: object | None = None

    def __init__(self, master, theme: dict) -> None:
        self.__background_color = theme.get("background_color")
        self.__text_color = theme.get("text_color")
        self.__button_color = theme.get("button_color")
        super().__init__(master, bg=self.__background_color)
        self.pack(expand=True, fill="both")

    def get_login_data(self) -> (dict[str, str] | None):
        if hasattr(self.__main, "name") and self.__main.name == "login":
            return {
                "type_interface": "login",
                "username": self.__cl_user.get(),
                "password": self.__cl_password.get()
            }
        elif hasattr(self.__main, "name") and self.__main.name == "reset_password":
            return {
                "type_interface": "reset_password",
                "username": self.__crp_user.get(),
                "new_username":  self.__crp_new_user.get(),
                "password": self.__crp_password.get(),
                "new_password": self.__crp_new_password.get(),
                "confirm_password": self.__crp_confirm_password.get()
            }

    def get_current_interface(self) -> (str | None):
        return self.__main.name if hasattr(self.__main, "name") else None

    def show_message(self, title: str, message: str, type_message: str = "showwarning") -> str:
        if type_message == "showwarning":
            return messagebox.showwarning(title, message)
        elif type_message == "showerror":
            return messagebox.showerror(title, message)
        elif type_message == "showinfo":
            return messagebox.showinfo(title, message)
        else:
            return messagebox.showinfo(title, message)

    def create_login(self) -> None:
        if hasattr(self.__main, "destroy"):
            self.__main.destroy()
        self.__main = Frame(self, bg=self.__background_color)
        self.__main.pack(padx=20, pady=10)
        setattr(self.__main, "name", "login")

        fr_title = Frame(self.__main, bg=self.__background_color)
        fr_title.pack()
        Label(fr_title, text="Iniciar sesión", font=Font(family="Arial", size=25), bg=self.__background_color, fg=self.__text_color).pack(pady=10)

        fr_content = Frame(self.__main, bg=self.__background_color)
        fr_content.pack(pady=30)
        arial_16 = Font(family="Arial", size=16)
        arial_12 = Font(family="Arial", size=12)
        Label(fr_content, text="Usuario", font=arial_16, bg=self.__background_color, fg=self.__text_color).grid(row=0, column=0, padx=10, pady=2)
        self.__cl_user = Entry(fr_content, width=20, justify="center", font=arial_12)
        self.__cl_user.grid(row=0, column=1, padx=10, pady=2)
        Label(fr_content, text="Contraseña", font=arial_16, bg=self.__background_color, fg=self.__text_color).grid(row=1, column=0, padx=10, pady=2)
        self.__cl_password = Entry(fr_content, width=20, justify="center", show="*", font=arial_12)
        self.__cl_password.grid(row=1, column=1, padx=10, pady=2)
        self.btn_login = Button(self.__main, text="Entrar", bg=self.__button_color, cursor="hand2", fg=self.__text_color, font=arial_12)
        self.btn_login.pack(pady=10, side="right")
        self.btn_login.bind("<Enter>", self.__on_enter)
        self.btn_login.bind("<Leave>", self.__on_leave)
        self.btn_toggle_reset_password = Button(self.__main, text="Cambiar contraseña", bg=self.__background_color, cursor="hand2", fg=self.__text_color, font=arial_12)
        self.btn_toggle_reset_password.pack(pady=10)
        self.btn_toggle_reset_password.bind("<Enter>", self.__on_enter)
        self.btn_toggle_reset_password.bind("<Leave>", self.__on_leave)

    def __on_enter(self, event: Event):
        event.widget["background"] = "#1E90FF" # Dodger Blue
        event.widget["foreground"] = "#FFFFFF"

    def __on_leave(self, event: Event):
        event.widget["background"] = self.__button_color
        event.widget["foreground"] = self.__text_color

    def create_reset_password(self) -> None:
        if hasattr(self.__main, "destroy"):
            self.__main.destroy()
        self.__main = Frame(self, bg=self.__background_color)
        self.__main.pack(padx=20, pady=10)
        setattr(self.__main, "name", "reset_password")

        fr_title = Frame(self.__main, bg=self.__background_color)
        fr_title.pack()
        Label(fr_title, text="Cambiar datos", font=Font(family="Arial", size=25), bg=self.__background_color, fg=self.__text_color).pack(pady=10)

        fr_content = Frame(self.__main, bg=self.__background_color)
        fr_content.pack()

        arial_16 = Font(family="Arial", size=16)
        arial_12 = Font(family="Arial", size=12)
        self.__crp_user = Entry(fr_content, width=20, justify="center", font=arial_12)
        self.__crp_user.grid(row=0, column=1, padx=10)
        Label(fr_content, text="Usuario nuevo", font=arial_16, bg=self.__background_color, fg=self.__text_color).grid(row=1, column=0, padx=10)
        self.__crp_new_user = Entry(fr_content, width=20, justify="center", font=arial_12)
        self.__crp_new_user.grid(row=1, column=1, padx=10)
        Label(fr_content, text="Contraseña actual", font=arial_16, bg=self.__background_color, fg=self.__text_color).grid(row=2, column=0, padx=10)
        self.__crp_password = Entry(fr_content, width=20, justify="center", show="*", font=arial_12)
        self.__crp_password.grid(row=2, column=1, padx=10)
        Label(fr_content, text="Contraseña nueva", font=arial_16, bg=self.__background_color, fg=self.__text_color).grid(row=3, column=0, padx=10)
        self.__crp_new_password = Entry(fr_content, width=20, justify="center", show="*", font=arial_12)
        self.__crp_new_password.grid(row=3, column=1, padx=10)
        Label(fr_content, text="Repetir contraseña", font=arial_16, bg=self.__background_color, fg=self.__text_color).grid(row=4, column=0, padx=10)
        self.__crp_confirm_password = Entry(fr_content, width=20, justify="center", show="*", font=arial_12)
        self.__crp_confirm_password.grid(row=4, column=1, padx=10)
        self.btn_change_password = Button(self.__main, text="Guardar", bg=self.__button_color, cursor="hand2", fg=self.__text_color, font=arial_12)
        self.btn_change_password.pack(pady=10, side="right")
        self.btn_change_password.bind("<Enter>", self.__on_enter)
        self.btn_change_password.bind("<Leave>", self.__on_leave)
        self.btn_toggle_login = Button(self.__main, text="Volver", bg=self.__background_color, cursor="hand2", fg=self.__text_color, font=arial_12)
        self.btn_toggle_login.pack(pady=10)
        self.btn_toggle_login.bind("<Enter>", self.__on_enter)
        self.btn_toggle_login.bind("<Leave>", self.__on_leave)


if __name__ == "__main__":
    root = Tk()
    app = LoginInterface(root, {
        "background_color": "#FFFFFF",
        "text_color": "#000000",
        "button_color": "#DDDDDD"
    })
    app.mainloop()
