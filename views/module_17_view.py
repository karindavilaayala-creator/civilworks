"""Vista Flask/Jinja independiente del módulo 17."""
class Module17View:
    template = "modules/module_17.html"
    def render(self, context):
        return self.template, context
