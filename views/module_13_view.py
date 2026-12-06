"""Vista Flask/Jinja independiente del módulo 13."""
class Module13View:
    template = "modules/module_13.html"
    def render(self, context):
        return self.template, context
