"""Vista Flask/Jinja independiente del módulo 15."""
class Module15View:
    template = "modules/module_15.html"
    def render(self, context):
        return self.template, context
