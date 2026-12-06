"""Controlador MVC del módulo 14: Gestión Documental & Expedientes Digitales."""
from models.module_14_model import Module14Model
from views.module_14_view import Module14View
class Module14Controller:
    def __init__(self):
        self.model = Module14Model()
        self.view = Module14View()
    def present(self, con, module, query="", tab="registros"):
        context = self.model.load(con, query)
        context.update(m=module, q=query, tab=tab)
        return self.view.render(context)
