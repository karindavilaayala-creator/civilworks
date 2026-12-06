"""Controlador MVC del módulo 13: Integración de Sensores IoT & Dispositivos."""
from models.module_13_model import Module13Model
from views.module_13_view import Module13View
class Module13Controller:
    def __init__(self):
        self.model = Module13Model()
        self.view = Module13View()
    def present(self, con, module, query="", tab="registros"):
        context = self.model.load(con, query)
        context.update(m=module, q=query, tab=tab)
        return self.view.render(context)
