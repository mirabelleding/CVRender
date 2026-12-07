# CVRender

[![PyPI](https://img.shields.io/pypi/v/CVRender?style=flat-square&label=PyPI)](https://pypi.org/project/CVRender/)
&nbsp;
[![Python](https://img.shields.io/badge/Python-3.11%2B-blue?style=flat-square)](https://pypi.org/project/CVRender/)
&nbsp;
[![License](https://img.shields.io/github/license/mirabelleding/CVRender?style=flat-square&label=License)](LICENSE)
</br>
[![Tests](https://img.shields.io/github/actions/workflow/status/mirabelleding/CVRender/tests.yml?branch=main&style=flat-square&label=Tests)](https://github.com/mirabelleding/CVRender/actions/workflows/tests.yml)

A declarative CV renderer for generating HTML and PDF documents from structured YAML specifications, with configurable layouts, interchangeable themes, inline Markdown and custom CSS styling.

## Installation


**Install from PyPI**

```bash
pip install CVRender
```

**Install from GitHub**

```bash
pip install git+https://github.com/mirabelleding/CVRender.git
```

Install Chromium for PDF rendering:

```bash
playwright install chromium
```

## CLI Reference

```bash
cvrender profile.yml                            # PDF output by default
cvrender profile.yml resume.pdf                 # explicit output destination
cvrender profile.yml resume.html                # HTML output
cvrender profile.yml --theme blue               # built-in theme
cvrender profile.yml --css custom.css           # custom CSS
cvrender profile.yml --theme blue --css custom.css
cvrender profile.yml --min-scale 80             # minimum page scaling (%) for PDF output; default: 90
```

*Custom CSS can be layered on top of built-in themes.*

## Examples

- [YAML Specification](examples/profile.yml)
- [Custom CSS](examples/custom.css)
- [PDF Previews](examples/previews/)

Available themes:
[Default](examples/previews/default.pdf) ·
[Slate](examples/previews/slate.pdf) ·
[Blue](examples/previews/blue.pdf) ·
[Teal](examples/previews/teal.pdf) ·
[Green](examples/previews/green.pdf) ·
[Burgundy](examples/previews/burgundy.pdf) ·
[Orange](examples/previews/orange.pdf) ·
[MI77](examples/previews/mi77.pdf)

[Custom Theme Example](examples/previews/custom.pdf)

## Advent

> Used to maintain résumés in HTML for flexibility in formatting and
> aesthetics, subsequently exporting them to PDF through a browser;
> a natural progression towards eliminating repetitive tasks and
> taking one more step away from frontend development.

## License

MIT License © MI77-LAB