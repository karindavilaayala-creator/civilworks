"""Controlador MVC del módulo 18: Impresión Térmica ESC/POS & Vouchers."""
from models.module_18_model import Module18Model
from views.module_18_view import Module18View
class Module18Controller:
    def __init__(self):
        self.model = Module18Model()
        self.view = Module18View()
    def present(self, con, module, query="", tab="registros"):
        context = self.model.load(con, query)
        context.update(m=module, q=query, tab=tab)
        return self.view.render(context)
