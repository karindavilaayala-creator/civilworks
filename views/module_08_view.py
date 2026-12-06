"""Vista Flask/Jinja independiente del módulo 8."""
class Module08View:
    template = "modules/module_08.html"
    def render(self, context):
        return self.template, context
