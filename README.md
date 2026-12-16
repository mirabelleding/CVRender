# CVRender

[![PyPI](https://img.shields.io/pypi/v/CVRender?style=flat-square&label=PyPI)](https://pypi.org/project/CVRender/)
&nbsp;
[![Python](https://img.shields.io/badge/Python-3.11%2B-blue?style=flat-square)](https://pypi.org/project/CVRender/)
&nbsp;
[![License](https://img.shields.io/github/license/mirabelleding/CVRender?style=flat-square&label=License)](LICENSE)
</br>
[![Tests](https://img.shields.io/github/actions/workflow/status/mirabelleding/CVRender/tests.yml?branch=main&style=flat-square&label=Tests)](https://github.com/mirabelleding/CVRender/actions/workflows/tests.yml)
&nbsp;
[![Coverage](https://img.shields.io/badge/Coverage-%E2%89%A595%25-green?style=flat-square)](pyproject.toml)

A declarative CV renderer for generating HTML and PDF documents
from structured YAML specifications, with configurable layouts,
automatic pagination, font scaling, interchangeable themes,
inline Markdown and custom CSS styling.
## Installation


**Install from PyPI**

```bash
pip install CVRender
```

**Install from GitHub**

```bash
pip install git+https://github.com/mirabelleding/CVRender.git
```

**Install Chromium for PDF rendering:**

```bash
playwright install chromium
```

## CLI Reference

### Initialization
```bash
cvrender init               # generate a starter profile.yml template
cvrender init resume.yml    # specify output destination
```

### Rendering
```bash
cvrender profile.yml                            # PDF output by default
cvrender profile.yml resume.pdf                 # explicit output destination
cvrender profile.yml resume.html                # HTML output
cvrender profile.yml --theme blue               # built-in theme
cvrender profile.yml --css custom.css           # custom CSS
cvrender profile.yml --theme blue \
    --css custom.css                            # layer Custom CSS over built-in theme
cvrender profile.yml --min-scale 80             # minimum page scaling (%) for PDF output; default: 90
cvrender profile.yml --pagination            # automatic pagination
```

### Pagination

Page boundaries are defined explicitly under `pages` in the YAML
specification by default. The renderer applies uniform content
scaling when necessary to fit the specified pages.

The `--pagination` flag disregards predefined page boundaries
and delegates pagination to the rendering engine, preserving
section and entry order.

- PDF: automatic page breaks according to rendered content dimensions.
- HTML: continuous document layout.

Automatic pagination preserves the requested font scale without
applying automatic content fitting (`--min-scale`).

## Document Configuration

### Font Scaling

Typography can be scaled proportionally through the optional
document-level `font_scale` parameter:

```yaml
font_scale: 1.05

profile:
  name: Name
```

The default ratio is `1.0`. Font scaling applies to both HTML
and PDF output independently of the automatic PDF content-fitting
mechanism.

### Multiline Content

Literal YAML block scalars (`|` and `|-`) preserve line breaks
within Markdown-enabled fields.

```yaml
- title: Introduction
  type: paragraph
  content: |-
    *First line.*

    Second line, separated by a blank line.
```

Folded scalars (`>` and `>-`) remain suitable for long paragraphs
without explicit line breaks.

## Examples

- [YAML Specification](https://github.com/mirabelleding/CVRender/blob/main/examples/profile.yml)
- [Custom CSS](https://github.com/mirabelleding/CVRender/blob/main/examples/custom.css)
- [PDF Previews](https://github.com/mirabelleding/CVRender/blob/main/examples/previews/)

**Available themes**:
[Default](https://github.com/mirabelleding/CVRender/blob/main/examples/previews/default.pdf) ·
[Slate](https://github.com/mirabelleding/CVRender/blob/main/examples/previews/slate.pdf) ·
[Blue](https://github.com/mirabelleding/CVRender/blob/main/examples/previews/blue.pdf) ·
[Teal](https://github.com/mirabelleding/CVRender/blob/main/examples/previews/teal.pdf) ·
[Green](https://github.com/mirabelleding/CVRender/blob/main/examples/previews/green.pdf) ·
[Burgundy](https://github.com/mirabelleding/CVRender/blob/main/examples/previews/burgundy.pdf) ·
[Orange](https://github.com/mirabelleding/CVRender/blob/main/examples/previews/orange.pdf) ·
[MI77](https://github.com/mirabelleding/CVRender/blob/main/examples/previews/mi77.pdf) ·
[Custom CSS Example](https://github.com/mirabelleding/CVRender/blob/main/examples/previews/custom.pdf)

## Advent

> Used to maintain résumés in HTML for flexibility in formatting and
> aesthetics, subsequently exporting them to PDF through a browser;
> a natural progression towards eliminating repetitive tasks and
> one more step away from frontend development.

## License

MIT License © MI77-LAB