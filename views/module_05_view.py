"""Vista Flask/Jinja independiente del módulo 5."""
class Module05View:
    template = "modules/module_05.html"
    def render(self, context):
        return self.template, context
