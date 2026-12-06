"""Vista Flask/Jinja independiente del módulo 14."""
class Module14View:
    template = "modules/module_14.html"
    def render(self, context):
        return self.template, context
