"""Vista Flask/Jinja independiente del módulo 9."""
class Module09View:
    template = "modules/module_09.html"
    def render(self, context):
        return self.template, context
