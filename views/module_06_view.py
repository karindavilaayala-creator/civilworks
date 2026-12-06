"""Vista Flask/Jinja independiente del módulo 6."""
class Module06View:
    template = "modules/module_06.html"
    def render(self, context):
        return self.template, context
