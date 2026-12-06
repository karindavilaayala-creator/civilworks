"""Controlador MVC del módulo 15: Automatización de Flujos de Trabajo."""
from models.module_15_model import Module15Model
from views.module_15_view import Module15View
class Module15Controller:
    def __init__(self):
        self.model = Module15Model()
        self.view = Module15View()
    def present(self, con, module, query="", tab="registros"):
        context = self.model.load(con, query)
        context.update(m=module, q=query, tab=tab)
        return self.view.render(context)
