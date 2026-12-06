"""Vista Flask/Jinja independiente del módulo 20."""
class Module20View:
    template = "modules/module_20.html"
    def render(self, context):
        return self.template, context
