"""Controlador MVC del módulo 16: Facturación Electrónica & Impuestos."""
from models.module_16_model import Module16Model
from views.module_16_view import Module16View
class Module16Controller:
    def __init__(self):
        self.model = Module16Model()
        self.view = Module16View()
    def present(self, con, module, query="", tab="registros"):
        context = self.model.load(con, query)
        context.update(m=module, q=query, tab=tab)
        return self.view.render(context)
