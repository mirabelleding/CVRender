import pytest
from ruamel.yaml import YAML
from ruamel.yaml.constructor import DuplicateKeyError

from cvrender import Renderer


def test_duplicate_yaml_keys(tmp_path):
    source = tmp_path / "invalid.yml"
    source.write_text(
        "profile:\n"
        "  name: First\n"
        "  name: Second\n",
        encoding="utf-8",
    )

    with pytest.raises(DuplicateKeyError):
        Renderer(source)


def test_html_rendering(renderer, tmp_path):
    output = tmp_path / "resume.html"

    assert renderer.render(output) == output

    html = output.read_text(encoding="utf-8")

    assert "MI77-LAB" in html
    assert "Technical Skills" in html
    assert "C-Inspiration-O" in html
    assert "Some interests" in html
    assert "<strong>bold</strong>" in html
    assert "<em>italic</em>" in html


def test_callable_renderer(renderer, tmp_path):
    output = tmp_path / "resume.html"

    assert renderer(output) == output
    assert output.exists()


def test_available_themes():
    themes = Renderer.available_themes()

    assert "default" in themes
    assert "mi77" in themes
    assert "base" not in themes
    assert themes == tuple(sorted(themes))


@pytest.mark.parametrize("theme", Renderer.available_themes())
def test_theme_rendering(renderer, tmp_path, theme):
    output = tmp_path / f"{theme}.html"

    renderer(output, theme=theme)

    assert output.exists()
    assert output.stat().st_size > 0


def test_custom_css(renderer, tmp_path):
    css = tmp_path / "custom.css"
    css.write_text(":root { --accent: #ff77aa; }")

    output = renderer(
        tmp_path / "resume.html",
        theme="blue",
        css=css,
    )

    assert "--accent: #ff77aa" in output.read_text()


def test_invalid_theme(renderer, tmp_path):
    with pytest.raises(ValueError, match="Unknown theme"):
        renderer(tmp_path / "resume.html", theme="unknown")


def test_invalid_output_format(renderer, tmp_path):
    with pytest.raises(ValueError, match="Unsupported output format"):
        renderer(tmp_path / "resume.docx")


@pytest.mark.parametrize("scale", [0, -10, 101, 90.5, True])
def test_invalid_min_scale(renderer, tmp_path, scale):
    with pytest.raises(ValueError, match="min_scale"):
        renderer(tmp_path / "resume.pdf", min_scale=scale)


def test_section_intro_rendering(document_data, tmp_path):
    for section in document_data["pages"][0]["sections"]:
        section["intro"] = "An introduction with **bold** and *italic*."

    source = tmp_path / "profile.yml"
    YAML().dump(document_data, source)

    output = Renderer(source)(tmp_path / "resume.html")
    html = output.read_text(encoding="utf-8")

    intro = (
        '<p class="section-intro">'
        'An introduction with <strong>bold</strong> and <em>italic</em>.'
        '</p>'
    )

    assert html.count(intro) == 4

    for section in document_data["pages"][0]["sections"]:
        heading = f"<h2>{section['title']}</h2>"
        following = html.split(heading, 1)[1].lstrip()

        assert following.startswith(intro)


@pytest.mark.parametrize("intro", [None, ""])
def test_empty_section_intro_rendering(document_data, tmp_path, intro):
    for section in document_data["pages"][0]["sections"]:
        section["intro"] = intro

    source = tmp_path / "profile.yml"
    YAML().dump(document_data, source)

    output = Renderer(source)(tmp_path / "resume.html")
    html = output.read_text(encoding="utf-8")

    assert '<p class="section-intro">' not in html