from pathlib import Path

import pytest
from ruamel.yaml import YAML


@pytest.fixture
def document_data() -> dict:
    return {
        "profile": {
            "name": "MI77-LAB",
            "location": "CyberRealm, Any",
            "email": "admin@mi77.lab",
            "links": {
                "GitHub": "https://github.com/mirabelleding",
            },
        },
        "pages": [
            {
                "sections": [
                    {
                        "title": "Profile Summary",
                        "type": "paragraph",
                        "content": "An example with **bold** and *italic*.",
                    },
                    {
                        "title": "Technical Skills",
                        "type": "categorized",
                        "items": {
                            "Languages": ["The languages"],
                        },
                    },
                    {
                        "title": "Experience",
                        "type": "entries",
                        "layout": "two_row",
                        "items": [
                            {
                                "name": "MI77-LAB",
                                "subtitle": "C-Inspiration-O",
                                "date": 2026,
                                "highlights": ["Experiment with ideas."],
                            },
                        ],
                    },
                    {
                        "title": "Interests",
                        "type": "bullets",
                        "items": ["Some interests"],
                    },
                ],
            },
        ],
    }


@pytest.fixture
def source(tmp_path, document_data) -> Path:
    path = tmp_path / "profile.yml"
    YAML().dump(document_data, path)
    return path


@pytest.fixture
def renderer(source):
    from cvrender import Renderer

    return Renderer(source)