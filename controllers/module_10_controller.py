"""Controlador MVC del módulo 10: Finanzas Operativas & Costeo Analítico."""
from models.module_10_model import Module10Model
from views.module_10_view import Module10View
class Module10Controller:
    def __init__(self):
        self.model = Module10Model()
        self.view = Module10View()
    def present(self, con, module, query="", tab="registros"):
        context = self.model.load(con, query)
        context.update(m=module, q=query, tab=tab)
        return self.view.render(context)
