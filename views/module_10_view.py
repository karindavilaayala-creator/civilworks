"""Vista Flask/Jinja independiente del módulo 10."""
class Module10View:
    template = "modules/module_10.html"
    def render(self, context):
        return self.template, context
