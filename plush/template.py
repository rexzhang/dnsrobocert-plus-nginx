from functools import cache
from typing import Any

from jinja2.environment import Template as jinjaTemplate
from jinja2.sandbox import SandboxedEnvironment


class Template:
    jinja_env = SandboxedEnvironment()

    @cache
    def get_template(self, template: str) -> jinjaTemplate:
        return self.jinja_env.from_string(template)

    def render(self, template_name: str, *args: Any, **kwargs: Any) -> str:
        return self.get_template(template_name).render(*args, **kwargs)
