"""Vista Flask/Jinja independiente del módulo 18."""
class Module18View:
    template = "modules/module_18.html"
    def render(self, context):
        return self.template, context
