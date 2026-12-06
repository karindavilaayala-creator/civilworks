"""Controlador MVC del módulo 11: Gestión de Proveedores & Compras."""
from models.module_11_model import Module11Model
from views.module_11_view import Module11View
class Module11Controller:
    def __init__(self):
        self.model = Module11Model()
        self.view = Module11View()
    def present(self, con, module, query="", tab="registros"):
        context = self.model.load(con, query)
        context.update(m=module, q=query, tab=tab)
        return self.view.render(context)
