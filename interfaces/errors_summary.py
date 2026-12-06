# -*- coding: utf-8 -*-
from .base import Base


class ErrorsSummaryInterface(Base):

    def __init__(self, master, theme: dict):
        super().__init__(master, theme, "Resumen de errores")
