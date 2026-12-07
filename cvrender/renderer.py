from importlib.resources import files
from io import BytesIO
from pathlib import Path

from jinja2 import Environment, PackageLoader, StrictUndefined
from markdown_it import MarkdownIt
from markupsafe import Markup
from playwright.sync_api import Page, sync_playwright
from pypdf import PdfReader
from ruamel.yaml import YAML

from .schema import Document


class Renderer:
    """Render YAML-based CV specifications into HTML or PDF documents.

    Supports configurable section layouts, interchangeable themes,
    custom CSS styling and automatic PDF content scaling.
    """

    DEFAULT_MIN_SCALE = 90  # percent

    def __init__(self, source: str | Path):
        """Load and validate a YAML document specification.

        Parameters
        ----------
        source : str or Path
            Path to the YAML specification.
        """
        self.source = Path(source)
        self.document = Document.model_validate(
            YAML(typ="safe").load(self.source)
        )

    def render(
        self,
        output: str | Path | None = None,
        *,
        theme: str = "default",
        css: str | Path | None = None,
        min_scale: int = DEFAULT_MIN_SCALE,
    ) -> Path:
        """Render the document to an HTML or PDF file.

        Parameters
        ----------
        output : str or Path, optional
            Output destination. The file extension determines the format.
            Defaults to the source path with a .pdf extension.
        theme : str, default "default"
            Name of a built-in theme.
        css : str or Path, optional
            Path to a custom CSS stylesheet layered over the selected theme.
        min_scale : int, default 90
            Minimum permitted PDF content scale, expressed as a percentage
            between 1 and 100.

        Returns
        -------
        Path
            Path to the generated document.

        Raises
        ------
        ValueError
            If the output format, theme or minimum scale is invalid,
            the content cannot fit within the specified pages,
            or the generated PDF page count differs from the specification.
        """
        output = Path(output) if output is not None else self.source.with_suffix(".pdf")

        if output.suffix.lower() not in (".html", ".pdf"):
            raise ValueError(f"Unsupported output format: {output.suffix}")

        if type(min_scale) is not int or not 1 <= min_scale <= 100:
            raise ValueError("min_scale must be an integer between 1 and 100")

        html = self._render_html(theme, css)

        if output.suffix.lower() == ".html":
            output.write_text(html, encoding="utf-8")
        else:
            self._render_pdf(html, output, min_scale)

        return output

    __call__ = render

    @staticmethod
    def available_themes() -> tuple[str, ...]:
        """Return the names of all available built-in themes."""

        styles = files("cvrender").joinpath("templates", "styles")

        return tuple(sorted(
            file.name.removesuffix(".css")
            for file in styles.iterdir()
            if file.is_file()
            and file.name.endswith(".css")
            and file.name != "base.css"
        ))

    def _compose_css(
        self,
        theme: str,
        css: str | Path | None,
    ) -> str:
        if theme not in self.available_themes():
            raise ValueError(f"Unknown theme: {theme}")

        styles = files("cvrender").joinpath("templates", "styles")

        names = ["base.css", "default.css"]
        if theme != "default":
            names.append(f"{theme}.css")

        stylesheet = [
            styles.joinpath(name).read_text(encoding="utf-8")
            for name in names
        ]

        if css is not None:
            stylesheet.append(Path(css).read_text(encoding="utf-8"))

        return "\n".join(stylesheet)

    def _render_html(
        self,
        theme: str,
        css: str | Path | None,
    ) -> str:
        env = Environment(
            loader=PackageLoader("cvrender", "templates"),
            autoescape=True,
            undefined=StrictUndefined,
        )

        markdown = MarkdownIt("zero").enable(["emphasis", "link"])
        env.filters["inline"] = lambda text: Markup(markdown.renderInline(text))

        return env.get_template("resume.html.j2").render(
            content=self.document.model_dump(mode="json"),
            stylesheet=self._compose_css(theme, css),
        )

    def _fit_pages(self, page: Page, min_scale: int) -> None:
        """Determine the largest shared content scale at which all pages fit.

        Raises ValueError if any page overflows at the minimum scale.
        """
        scale = page.evaluate(
            """minScale => {
                const root = document.documentElement;
                const pages = [...document.querySelectorAll('.page')];

                const fits = sheet => {
                    const style = getComputedStyle(sheet);
                    const content = sheet.querySelector('.page-content');

                    const available = parseFloat(style.minHeight)
                        - parseFloat(style.paddingTop)
                        - parseFloat(style.paddingBottom)
                        - parseFloat(style.borderTopWidth)
                        - parseFloat(style.borderBottomWidth);

                    return content.getBoundingClientRect().height <= available - 1
                        && content.scrollWidth <= content.clientWidth + 1;
                };

                for (let percent = 100; percent >= minScale; percent--) {
                    root.style.setProperty('--content-scale', percent / 100);

                    if (pages.every(fits))
                        return percent / 100;
                }

                return null;
            }""",
            min_scale,
        )

        if scale is None:
            raise ValueError(
                f"Content does not fit at {min_scale}% scale. "
                "Redistribute content across pages or adjust the CSS."
            )

    def _render_pdf(
        self,
        html: str,
        output: Path,
        min_scale: int,
    ) -> None:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)

            try:
                page = browser.new_page()
                page.emulate_media(media="print")
                page.set_content(html, wait_until="load")
                page.evaluate("document.fonts.ready")

                self._fit_pages(page, min_scale)

                pdf = page.pdf(
                    prefer_css_page_size=True,
                    print_background=True,
                    display_header_footer=False,
                )

            finally:
                browser.close()

        expected = len(self.document.pages)
        actual = len(PdfReader(BytesIO(pdf)).pages)

        if actual != expected:
            raise ValueError(
                f"Expected {expected} PDF pages, but generated {actual}."
            )

        output.write_bytes(pdf)