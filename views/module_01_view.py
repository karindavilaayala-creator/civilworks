"""Vista Flask/Jinja independiente del módulo 1."""
class Module01View:
    template = "modules/module_01.html"
    def render(self, context):
        return self.template, context
