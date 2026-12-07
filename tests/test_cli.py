import sys

import pytest

from cvrender import Renderer
from cvrender.cli import main


def test_cli_argument_forwarding(source, tmp_path, monkeypatch):
    output = tmp_path / "resume.pdf"
    css = tmp_path / "custom.css"

    received = {}

    def mock_render(self, output, **kwargs):
        received.update(output=output, **kwargs)
        return output

    monkeypatch.setattr(Renderer, "render", mock_render)

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "cvrender",
            str(source),
            str(output),
            "--theme", "blue",
            "--css", str(css),
            "--min-scale", "80",
        ],
    )

    main()

    assert received == {
        "output": output,
        "theme": "blue",
        "css": css,
        "min_scale": 80,
    }


def test_cli_html_output(source, tmp_path, monkeypatch):
    output = tmp_path / "resume.html"

    monkeypatch.setattr(
        sys,
        "argv",
        ["cvrender", str(source), str(output)],
    )

    main()

    assert output.exists()


def test_cli_invalid_theme(source, monkeypatch):
    monkeypatch.setattr(
        sys,
        "argv",
        ["cvrender", str(source), "--theme", "unknown"],
    )

    with pytest.raises(SystemExit) as exc:
        main()

    assert exc.value.code == 2


def test_cli_invalid_yaml(tmp_path, monkeypatch, capsys):
    source = tmp_path / "invalid.yml"
    source.write_text("profile: [", encoding="utf-8")

    monkeypatch.setattr(
        sys, "argv", ["cvrender", str(source)]
    )

    with pytest.raises(SystemExit) as exc:
        main()

    assert exc.value.code == 2
    assert capsys.readouterr().err