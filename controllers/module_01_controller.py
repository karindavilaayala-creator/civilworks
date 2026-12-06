"""Controlador MVC del módulo 1: Core & Configuración Central."""
from models.module_01_model import Module01Model
from views.module_01_view import Module01View
class Module01Controller:
    def __init__(self):
        self.model = Module01Model()
        self.view = Module01View()
    def present(self, con, module, query="", tab="registros"):
        context = self.model.load(con, query)
        context.update(m=module, q=query, tab=tab)
        return self.view.render(context)
