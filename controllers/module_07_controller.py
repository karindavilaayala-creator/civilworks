"""Controlador MVC del módulo 7: Planificación & Programación Operativa."""
from models.module_07_model import Module07Model
from views.module_07_view import Module07View
class Module07Controller:
    def __init__(self):
        self.model = Module07Model()
        self.view = Module07View()
    def present(self, con, module, query="", tab="registros"):
        context = self.model.load(con, query)
        context.update(m=module, q=query, tab=tab)
        return self.view.render(context)
