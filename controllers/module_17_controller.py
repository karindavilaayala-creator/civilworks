"""Controlador MVC del módulo 17: Generación de Reportes PDF Administrativos."""
from models.module_17_model import Module17Model
from views.module_17_view import Module17View
class Module17Controller:
    def __init__(self):
        self.model = Module17Model()
        self.view = Module17View()
    def present(self, con, module, query="", tab="registros"):
        context = self.model.load(con, query)
        context.update(m=module, q=query, tab=tab)
        return self.view.render(context)
