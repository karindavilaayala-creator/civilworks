"""Vista Flask/Jinja independiente del módulo 2."""
class Module02View:
    template = "modules/module_02.html"
    def render(self, context):
        return self.template, context
