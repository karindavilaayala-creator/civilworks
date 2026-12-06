"""Controlador MVC del módulo 19: Trazabilidad QR & Validación Criptográfica."""
from models.module_19_model import Module19Model
from views.module_19_view import Module19View
class Module19Controller:
    def __init__(self):
        self.model = Module19Model()
        self.view = Module19View()
    def present(self, con, module, query="", tab="registros"):
        context = self.model.load(con, query)
        context.update(m=module, q=query, tab=tab)
        return self.view.render(context)
