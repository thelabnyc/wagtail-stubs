from collections.abc import Generator, Sequence
from typing import Any, Literal, Self, overload

from django.core import checks
from django.core.validators import BaseValidator
from django.db import models
from django.db.backends.base.base import BaseDatabaseWrapper
from django.db.models import Field
from django.db.models.expressions import Expression
from django.db.models.lookups import Lookup, Transform
from django.forms import Field as FormField
from django.utils.functional import cached_property
from typing_extensions import TypeVar
from wagtail.blocks import Block, BlockField, StreamBlock, StreamValue
from wagtail.blocks.base import BoundBlock

class NoFutureDateValidator(BaseValidator):
    message: str
    code: str
    def __init__(self, message: str | None = None) -> None: ...
    def __call__(self, value: Any) -> None: ...

_ST_RichText_contra = TypeVar("_ST_RichText_contra", contravariant=True, default=str)
_GT_RichText_co = TypeVar("_GT_RichText_co", covariant=True, default=str)

class RichTextField(models.TextField[_ST_RichText_contra, _GT_RichText_co]):
    editor: str
    features: list[str] | None
    @overload
    def __init__(
        self,
        *args: Any,
        editor: str = "default",
        features: list[str] | None = None,
        null: Literal[False] = False,
        **kwargs: Any,
    ) -> None: ...
    @overload
    def __init__(
        self: RichTextField[str | None, str | None],
        *args: Any,
        editor: str = "default",
        features: list[str] | None = None,
        null: Literal[True],
        **kwargs: Any,
    ) -> None: ...
    # Lets a subclass that isn't generic (`class Sub(RichTextField): ...`) still match `null=True`.
    @overload
    def __init__(
        self,
        *args: Any,
        editor: str = "default",
        features: list[str] | None = None,
        null: bool,
        **kwargs: Any,
    ) -> None: ...
    def clone(self) -> Self: ...
    def formfield(self, **kwargs: Any) -> FormField: ...
    def get_searchable_content(self, value: str) -> list[str]: ...
    def extract_references(self, value: str) -> Generator[tuple[str, str, str, str]]: ...

class Creator:
    field: Field[Any, Any]
    def __init__(self, field: Field[Any, Any]) -> None: ...
    def __get__(self, obj: models.Model | None, type: type | None = None) -> StreamValue[Any]: ...
    def __set__(self, obj: models.Model, value: StreamValue[Any] | list[Any] | str | None) -> None: ...

class StreamField[StreamBlockT: StreamBlock[Any]](models.Field):
    block_opts: dict[str, Any]
    block_types_arg: type[StreamBlock[Any]] | StreamBlock[Any] | Sequence[tuple[str, Block]]
    block_lookup: dict[str, Any] | None
    def __init__(
        self,
        block_types: type[StreamBlockT] | StreamBlockT | Sequence[tuple[str, Block]],
        use_json_field: bool | None = True,
        block_lookup: dict[str, Any] | None = None,
        *,
        min_num: int | None = ...,
        max_num: int | None = ...,
        block_counts: dict[str, dict[str, int]] | None = ...,
        collapsed: bool = ...,
        **kwargs: Any,
    ) -> None: ...
    @cached_property
    def stream_block(self) -> StreamBlockT: ...
    @property
    def json_field(self) -> models.JSONField[Any, Any]: ...
    def get_internal_type(self) -> str: ...
    def get_lookup(self, lookup_name: str) -> type[Lookup[Any]] | None: ...
    def get_transform(self, lookup_name: str) -> type[Transform[Any]] | None: ...
    def deconstruct(self) -> tuple[str, str, list[Any], dict[str, Any]]: ...
    def to_python(self, value: str | list[Any] | StreamValue[Any] | None) -> StreamValue[Any]: ...
    def get_prep_value(self, value: StreamValue[Any] | None) -> str | None: ...
    def get_db_prep_value(
        self, value: str | None, connection: BaseDatabaseWrapper, prepared: bool = False
    ) -> str | None: ...
    def from_db_value(
        self, value: str | None, expression: Expression, connection: BaseDatabaseWrapper
    ) -> StreamValue[Any]: ...
    def formfield(self, **kwargs: Any) -> BlockField: ...
    def get_default(self) -> StreamValue[Any]: ...
    def value_to_string(self, obj: models.Model) -> str: ...
    def get_searchable_content(self, value: StreamValue[Any]) -> list[str]: ...
    def extract_references(self, value: StreamValue[Any]) -> Generator[tuple[str, str, str, str]]: ...
    def get_block_by_content_path(self, value: StreamValue[Any], path_elements: list[str]) -> BoundBlock | None: ...
    def check(self, **kwargs: Any) -> list[checks.Error]: ...
    def contribute_to_class(self, cls: type[models.Model], name: str, **kwargs: Any) -> None: ...
