"""Controlador MVC del módulo 8: Mantenimiento Preventivo & Correctivo."""
from models.module_08_model import Module08Model
from views.module_08_view import Module08View
class Module08Controller:
    def __init__(self):
        self.model = Module08Model()
        self.view = Module08View()
    def present(self, con, module, query="", tab="registros"):
        context = self.model.load(con, query)
        context.update(m=module, q=query, tab=tab)
        return self.view.render(context)
