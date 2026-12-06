"""Controlador MVC del módulo 6: Auditoría & Trazabilidad Transaccional."""
from models.module_06_model import Module06Model
from views.module_06_view import Module06View
class Module06Controller:
    def __init__(self):
        self.model = Module06Model()
        self.view = Module06View()
    def present(self, con, module, query="", tab="registros"):
        context = self.model.load(con, query)
        context.update(m=module, q=query, tab=tab)
        return self.view.render(context)
