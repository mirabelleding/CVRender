import argparse
from pathlib import Path

from playwright.sync_api import Error as PlaywrightError
from pydantic import ValidationError
from ruamel.yaml.error import YAMLError

from .renderer import Renderer


def main() -> None:
    parser = argparse.ArgumentParser(prog="cvrender")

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

    args = parser.parse_args()

    try:
        Renderer(args.source).render(
            args.output,
            theme=args.theme,
            css=args.css,
            min_scale=args.min_scale,
        )
    except (
        YAMLError, ValidationError, ValueError,
        OSError, PlaywrightError
    ) as exc:
        parser.exit(2, f"CVRender: {exc}\n")