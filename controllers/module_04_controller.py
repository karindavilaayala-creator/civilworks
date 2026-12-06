"""Controlador MVC del módulo 4: Logística, Kardex & Inventarios."""
from models.module_04_model import Module04Model
from views.module_04_view import Module04View
class Module04Controller:
    def __init__(self):
        self.model = Module04Model()
        self.view = Module04View()
    def present(self, con, module, query="", tab="registros"):
        context = self.model.load(con, query)
        context.update(m=module, q=query, tab=tab)
        return self.view.render(context)
