"""Controlador MVC del módulo 3: Telemetría & Monitoreo en Tiempo Real."""
from models.module_03_model import Module03Model
from views.module_03_view import Module03View
class Module03Controller:
    def __init__(self):
        self.model = Module03Model()
        self.view = Module03View()
    def present(self, con, module, query="", tab="registros"):
        context = self.model.load(con, query)
        context.update(m=module, q=query, tab=tab)
        return self.view.render(context)
