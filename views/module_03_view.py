"""Vista Flask/Jinja independiente del módulo 3."""
class Module03View:
    template = "modules/module_03.html"
    def render(self, context):
        return self.template, context
