import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
pyproject = tomllib.loads((ROOT / 'pyproject.toml').read_text())

project = 'Messaging Patterns'
author = 'Rangertaha'
copyright = '2014, Rangertaha'
release = version = pyproject['project']['version']

extensions = ['myst_parser', 'sphinxcontrib.mermaid']
myst_fence_as_directive = ['mermaid']
myst_heading_anchors = 3

exclude_patterns = ['_build']

html_theme = 'furo'
html_title = 'Messaging Patterns'
