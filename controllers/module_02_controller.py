"""Controlador MVC del módulo 2: Operaciones & Procesos de Negocio."""
from models.module_02_model import Module02Model
from views.module_02_view import Module02View
class Module02Controller:
    def __init__(self):
        self.model = Module02Model()
        self.view = Module02View()
    def present(self, con, module, query="", tab="registros"):
        context = self.model.load(con, query)
        context.update(m=module, q=query, tab=tab)
        return self.view.render(context)
