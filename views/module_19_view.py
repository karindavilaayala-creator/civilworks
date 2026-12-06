"""Vista Flask/Jinja independiente del módulo 19."""
class Module19View:
    template = "modules/module_19.html"
    def render(self, context):
        return self.template, context
