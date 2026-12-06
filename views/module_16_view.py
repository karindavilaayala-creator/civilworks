"""Vista Flask/Jinja independiente del módulo 16."""
class Module16View:
    template = "modules/module_16.html"
    def render(self, context):
        return self.template, context
