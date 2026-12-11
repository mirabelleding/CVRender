import pytest
from cvrender.schema import Document, Entry, TimelineItem
from pydantic import ValidationError


def test_valid_document(document_data):
    document = Document.model_validate(document_data)

    assert document.profile.name == "MI77-LAB"
    assert len(document.pages) == 1
    assert len(document.pages[0].sections) == 4


@pytest.mark.parametrize("model, fields", [
    (Entry, {"name": "MI77-LAB"}),
    (TimelineItem, {"subtitle": "Some Role"}),
])
@pytest.mark.parametrize("date, expected", [
    (2026, "2026"),
    ("2026", "2026"),
    ("2024 – Present", "2024 – Present"),
    (None, None),
])
def test_date_coercion(model, fields, date, expected):
    assert model(**fields, date=date).date == expected


def test_unknown_field(document_data):
    document_data["profile"]["unknown"] = "value"

    with pytest.raises(ValidationError):
        Document.model_validate(document_data)


def test_empty_pages(document_data):
    document_data["pages"] = []

    with pytest.raises(ValidationError):
        Document.model_validate(document_data)


def test_empty_sections(document_data):
    document_data["pages"][0]["sections"] = []

    with pytest.raises(ValidationError):
        Document.model_validate(document_data)


def test_invalid_section_type(document_data):
    document_data["pages"][0]["sections"][0]["type"] = "unknown"

    with pytest.raises(ValidationError):
        Document.model_validate(document_data)


def test_invalid_url():
    with pytest.raises(ValidationError):
        Entry(name="Example", url="not-a-url")

@pytest.mark.parametrize("intro", [
    None,
    "",
    "An introductory paragraph with **Markdown**.",
])
def test_section_intro(document_data, intro):
    for section in document_data["pages"][0]["sections"]:
        section["intro"] = intro

    document = Document.model_validate(document_data)

    assert all(
        section.intro == intro
        for section in document.pages[0].sections
    )


def test_section_intro_default(document_data):
    document = Document.model_validate(document_data)

    assert all(
        section.intro is None
        for section in document.pages[0].sections
    )


@pytest.mark.parametrize("intro", [123, True, [], {}])
def test_invalid_section_intro(document_data, intro):
    document_data["pages"][0]["sections"][0]["intro"] = intro

    with pytest.raises(ValidationError):
        Document.model_validate(document_data)