"""Controlador MVC del módulo 9: Calidad, Inocuidad & Seguridad HSEQ."""
from models.module_09_model import Module09Model
from views.module_09_view import Module09View
class Module09Controller:
    def __init__(self):
        self.model = Module09Model()
        self.view = Module09View()
    def present(self, con, module, query="", tab="registros"):
        context = self.model.load(con, query)
        context.update(m=module, q=query, tab=tab)
        return self.view.render(context)
