"""Controlador MVC del módulo 20: Analytics, Dashboards & Exportación."""
from models.module_20_model import Module20Model
from views.module_20_view import Module20View
class Module20Controller:
    def __init__(self):
        self.model = Module20Model()
        self.view = Module20View()
    def present(self, con, module, query="", tab="registros"):
        context = self.model.load(con, query)
        context.update(m=module, q=query, tab=tab)
        return self.view.render(context)
