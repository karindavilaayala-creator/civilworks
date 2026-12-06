"""Vista Flask/Jinja independiente del módulo 7."""
class Module07View:
    template = "modules/module_07.html"
    def render(self, context):
        return self.template, context
