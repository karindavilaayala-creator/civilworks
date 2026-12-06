"""Vista Flask/Jinja independiente del módulo 11."""
class Module11View:
    template = "modules/module_11.html"
    def render(self, context):
        return self.template, context
