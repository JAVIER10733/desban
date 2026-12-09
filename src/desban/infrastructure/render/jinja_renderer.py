from __future__ import annotations

from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from desban.domain.ports.renderer import Renderer


class JinjaRenderer(Renderer):
    def __init__(self, templates_dir: Path) -> None:
        if not templates_dir.exists():
            raise FileNotFoundError(f"templates_dir no existe: {templates_dir}")
        self._env = Environment(
            loader=FileSystemLoader(str(templates_dir)),
            autoescape=select_autoescape(enabled_extensions=()),
            keep_trailing_newline=True,
        )

    async def render(self, plantilla: str, contexto: dict) -> str:
        tpl = self._env.get_template(plantilla)
        return tpl.render(**contexto)