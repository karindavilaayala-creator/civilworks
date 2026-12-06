"""Controlador MVC del módulo 5: Gestión de Usuarios & Control de Accesos."""
from models.module_05_model import Module05Model
from views.module_05_view import Module05View
class Module05Controller:
    def __init__(self):
        self.model = Module05Model()
        self.view = Module05View()
    def present(self, con, module, query="", tab="registros"):
        context = self.model.load(con, query)
        context.update(m=module, q=query, tab=tab)
        return self.view.render(context)
