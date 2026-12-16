import argparse
import sys
from importlib.resources import files
from pathlib import Path

from playwright.sync_api import Error as PlaywrightError
from pydantic import ValidationError
from ruamel.yaml.error import YAMLError

from .renderer import Renderer


def _init(argv: list[str]) -> None:
    parser = argparse.ArgumentParser(prog="cvrender init")

    parser.add_argument(
        "output",
        type=Path,
        nargs="?",
        default=Path("profile.yml"),
    )

    args = parser.parse_args(argv)

    try:
        template = files("cvrender").joinpath("templates", "profile.yml")
        args.output.write_bytes(template.read_bytes())

    except OSError as exc:
        parser.exit(2, f"CVRender: {exc}\n")

    print(f"Created {args.output}")


def main() -> None:
    argv = sys.argv[1:]

    if argv[:1] == ["init"]:
        _init(argv[1:])
        return

    parser = argparse.ArgumentParser(
        prog="cvrender",
        epilog="Use 'cvrender init --help' to generate a starter YAML specification.",
    )

    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path, nargs="?")

    parser.add_argument(
        "--theme",
        choices=Renderer.available_themes(),
        default="default",
    )

    parser.add_argument("--css", type=Path)

    parser.add_argument(
        "--min-scale",
        type=int,
        default=Renderer.DEFAULT_MIN_SCALE,
        help="Minimum permitted PDF content scale in percent",
    )

    parser.add_argument(
        "--pagination",
        action="store_true",
        help="Automatically determine page boundaries",
    )

    args = parser.parse_args(argv)

    try:
        Renderer(args.source).render(
            args.output,
            theme=args.theme,
            css=args.css,
            min_scale=args.min_scale,
            pagination=args.pagination,
        )

    except (
        YAMLError, ValidationError, ValueError,
        OSError, PlaywrightError
    ) as exc:
        parser.exit(2, f"CVRender: {exc}\n")