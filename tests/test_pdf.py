from pathlib import Path
from types import SimpleNamespace

import pytest
from pypdf import PdfReader
from ruamel.yaml import YAML

from cvrender import Renderer


def test_default_pdf_output(renderer, source):
    output = renderer()

    assert output == source.with_suffix(".pdf")
    assert output.exists()

    pdf = PdfReader(output)

    assert len(pdf.pages) == 1
    assert "MI77-LAB" in pdf.pages[0].extract_text()


def test_multiple_pages(document_data, tmp_path):
    document_data["pages"] *= 2

    source = tmp_path / "profile.yml"
    YAML().dump(document_data, source)

    output = Renderer(source)()

    assert len(PdfReader(output).pages) == 2


def test_letter_dimensions(renderer, tmp_path):
    output = renderer(tmp_path / "letter.pdf")
    page = PdfReader(output).pages[0]

    assert float(page.mediabox.width) == pytest.approx(612, abs=1)
    assert float(page.mediabox.height) == pytest.approx(792, abs=1)


def test_a4_dimensions(renderer, tmp_path):
    css = tmp_path / "a4.css"

    css.write_text("""
        :root {
            --page-width: 210mm;
            --page-height: 297mm;
        }
    """)

    output = renderer(tmp_path / "a4.pdf", css=css)
    page = PdfReader(output).pages[0]

    assert float(page.mediabox.width) == pytest.approx(595.28, abs=2)
    assert float(page.mediabox.height) == pytest.approx(841.89, abs=2)


def test_content_overflow(renderer, tmp_path):
    css = tmp_path / "overflow.css"
    css.write_text(".page-content { min-height: 20in; }")

    output = tmp_path / "overflow.pdf"

    with pytest.raises(ValueError, match="Content does not fit"):
        renderer(output, css=css)

    assert not output.exists()


def test_automatic_scaling(renderer, tmp_path):
    css = tmp_path / "scaling.css"
    css.write_text(".page-content { min-height: 10.5in; }")

    output = tmp_path / "scaled.pdf"

    with pytest.raises(ValueError, match="Content does not fit"):
        renderer(output, css=css, min_scale=100)

    renderer(output, css=css, min_scale=90)

    assert len(PdfReader(output).pages) == 1


def test_example_document(tmp_path):
    source = (
        Path(__file__).resolve().parents[1]
        / "examples"
        / "profile.yml"
    )

    output = Renderer(source)(tmp_path / "example.pdf")

    assert len(PdfReader(output).pages) == 2


def test_pdf_page_count_mismatch(renderer, tmp_path, monkeypatch):
    monkeypatch.setattr(
        "cvrender.renderer.PdfReader",
        lambda _: SimpleNamespace(pages=[None, None]),
    )

    output = tmp_path / "mismatch.pdf"

    with pytest.raises(
        ValueError,
        match="Expected 1 PDF pages, but generated 2",
    ):
        renderer(output)

    assert not output.exists()