"""Vista Flask/Jinja independiente del módulo 12."""
class Module12View:
    template = "modules/module_12.html"
    def render(self, context):
        return self.template, context
