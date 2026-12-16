from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class Schema(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Profile(Schema):
    name: str
    subtitle: str | None = None
    location: str | None = None
    email: str | None = None
    phone: str | None = None
    links: dict[str, HttpUrl] = Field(default_factory=dict)


class TimelineItem(Schema):
    subtitle: str
    date: str | None = Field(
        default=None,
        coerce_numbers_to_str=True,
    )
    location: str | None = None


class Entry(Schema):
    name: str
    subtitle: str | None = None
    date: str | None = Field(
        default=None,
        coerce_numbers_to_str=True,
    )
    location: str | None = None
    url: HttpUrl | None = None
    description: str | None = None
    details: list[str] = Field(default_factory=list)
    highlights: list[str] = Field(default_factory=list)
    timeline: list[TimelineItem] = Field(default_factory=list)


class BaseSection(Schema):
    title: str
    intro: str | None = None


class ParagraphSection(BaseSection):
    type: Literal["paragraph"]
    content: str


class CategorizedSection(BaseSection):
    type: Literal["categorized"]
    items: dict[str, list[str]] = Field(min_length=1)


class BulletSection(BaseSection):
    type: Literal["bullets"]
    items: list[str] = Field(min_length=1)


class EntrySection(BaseSection):
    type: Literal["entries"]
    layout: Literal["inline", "stacked", "two_row"] = "stacked"
    items: list[Entry] = Field(min_length=1)


Section = Annotated[
    ParagraphSection
    | CategorizedSection
    | BulletSection
    | EntrySection,
    Field(discriminator="type"),
]


class Page(Schema):
    sections: list[Section] = Field(min_length=1)


class Document(Schema):
    font_scale: float = Field(
        default=1.0,
        gt=0,
        strict=True,
        allow_inf_nan=False,
    )
    profile: Profile
    pages: list[Page] = Field(min_length=1)