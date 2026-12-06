"""Controlador MVC del módulo 12: CRM, Venta & Atención a Clientes."""
from models.module_12_model import Module12Model
from views.module_12_view import Module12View
class Module12Controller:
    def __init__(self):
        self.model = Module12Model()
        self.view = Module12View()
    def present(self, con, module, query="", tab="registros"):
        context = self.model.load(con, query)
        context.update(m=module, q=query, tab=tab)
        return self.view.render(context)
