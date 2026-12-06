"""Vista Flask/Jinja independiente del módulo 4."""
class Module04View:
    template = "modules/module_04.html"
    def render(self, context):
        return self.template, context
