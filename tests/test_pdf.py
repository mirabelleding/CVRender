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

    output = Renderer(source)(
        tmp_path / "example.pdf",
        pagination=True,
    )

    pdf = PdfReader(output)
    text = "\n".join(page.extract_text() for page in pdf.pages)

    assert len(pdf.pages) >= 1
    assert "MI77-LAB" in text
    assert "about this document" in text.casefold()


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


def test_pagination_consolidates_pages(document_data, tmp_path):
    document_data["pages"] = [
        {
            "sections": [{
                "title": "First Section",
                "type": "paragraph",
                "content": "First content.",
            }],
        },
        {
            "sections": [{
                "title": "Second Section",
                "type": "paragraph",
                "content": "Second content.",
            }],
        },
    ]

    source = tmp_path / "profile.yml"
    YAML().dump(document_data, source)

    renderer = Renderer(source)
    manual = renderer(tmp_path / "manual.pdf")
    automatic = renderer(
        tmp_path / "automatic.pdf",
        pagination=True,
    )

    assert len(PdfReader(manual).pages) == 2

    pdf = PdfReader(automatic)
    assert len(pdf.pages) == 1

    text = pdf.pages[0].extract_text()

    assert text.count("MI77-LAB") == 1
    assert text.index("First content.") < text.index("Second content.")


def test_pagination_expands_pages(document_data, tmp_path):
    names = [f"Repository {i:02d}" for i in range(12)]

    document_data["pages"] = [{
        "sections": [{
            "title": "Repositories",
            "type": "entries",
            "layout": "inline",
            "items": [{"name": name} for name in names],
        }],
    }]

    source = tmp_path / "profile.yml"
    YAML().dump(document_data, source)

    css = tmp_path / "pagination.css"
    css.write_text(
        ".entry { min-height: 1.5in; }",
        encoding="utf-8",
    )

    renderer = Renderer(source)

    with pytest.raises(ValueError, match="Content does not fit"):
        renderer(
            tmp_path / "manual.pdf",
            css=css,
            min_scale=100,
        )

    output = renderer(
        tmp_path / "automatic.pdf",
        css=css,
        pagination=True,
        min_scale=100,
    )

    pdf = PdfReader(output)
    text = "\n".join(page.extract_text() for page in pdf.pages)

    assert len(pdf.pages) > 1
    assert text.count("MI77-LAB") == 1
    assert text.upper().count("REPOSITORIES") == 1
    assert all(text.count(name) == 1 for name in names)
    assert [text.index(name) for name in names] == sorted(
        text.index(name) for name in names
    )

    for page in pdf.pages:
        assert float(page.mediabox.width) == pytest.approx(
            612, abs=1,
        )
        assert float(page.mediabox.height) == pytest.approx(
            792, abs=1,
        )