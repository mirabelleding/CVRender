import sys

import pytest

from cvrender import Renderer
from cvrender.cli import main


@pytest.mark.parametrize("pagination", [False, True])
def test_cli_argument_forwarding(
    source, tmp_path, monkeypatch, pagination,
):
    output = tmp_path / "resume.pdf"
    css = tmp_path / "custom.css"

    received = {}

    def mock_render(self, output, **kwargs):
        received.update(output=output, **kwargs)
        return output

    monkeypatch.setattr(Renderer, "render", mock_render)

    argv = [
        "cvrender",
        str(source),
        str(output),
        "--theme", "blue",
        "--css", str(css),
        "--min-scale", "80",
    ]

    if pagination:
        argv.append("--pagination")

    monkeypatch.setattr(sys, "argv", argv)

    main()

    assert received == {
        "output": output,
        "theme": "blue",
        "css": css,
        "min_scale": 80,
        "pagination": pagination,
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

@pytest.mark.parametrize("filename", [None, "resume.yml"])
@pytest.mark.parametrize("exists", [False, True])
def test_cli_init(filename, exists, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    output = tmp_path / (filename or "profile.yml")

    if exists:
        output.write_text("existing content", encoding="utf-8")

    argv = ["cvrender", "init"]

    if filename is not None:
        argv.append(filename)

    monkeypatch.setattr(sys, "argv", argv)

    main()

    assert output.exists()
    assert Renderer(output)(tmp_path / "resume.html").exists()


def test_cli_init_invalid_path(tmp_path, monkeypatch):
    output = tmp_path / "nonexistent" / "profile.yml"

    monkeypatch.setattr(
        sys,
        "argv",
        ["cvrender", "init", str(output)],
    )

    with pytest.raises(SystemExit) as exc:
        main()

    assert exc.value.code == 2