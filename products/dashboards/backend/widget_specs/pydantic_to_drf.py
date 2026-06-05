from __future__ import annotations

import types
from enum import Enum
from typing import Annotated, Any, Literal, Union, cast, get_args, get_origin

from drf_spectacular.utils import extend_schema_field
from pydantic import BaseModel
from pydantic.fields import FieldInfo
from rest_framework import serializers

_SERIALIZER_CACHE: dict[type[BaseModel], type[serializers.Serializer]] = {}

_STRING_OR_STRING_LIST_OPENAPI_SCHEMA = {
    "oneOf": [
        {"type": "string"},
        {"type": "array", "items": {"type": "string"}},
    ],
    "nullable": True,
}


@extend_schema_field(_STRING_OR_STRING_LIST_OPENAPI_SCHEMA)
class StringOrStringListField(serializers.Field):
    """Widget filter value: a single string, list of strings, or null."""

    def to_internal_value(self, data: object) -> str | list[str] | None:
        if data is None:
            return None
        if isinstance(data, str):
            return data
        if isinstance(data, list) and all(isinstance(item, str) for item in data):
            return cast(list[str], data)
        raise serializers.ValidationError("value must be a string, list of strings, or null.")

    def to_representation(self, value: str | list[str] | None) -> str | list[str] | None:
        return value


def _unwrap_annotated(annotation: Any) -> tuple[Any, FieldInfo | None]:
    if get_origin(annotation) is Annotated:
        args = get_args(annotation)
        if not args:
            return annotation, None
        base = args[0]
        field_info = next((arg for arg in args[1:] if isinstance(arg, FieldInfo)), None)
        return base, field_info
    return annotation, None


def _is_optional(annotation: Any) -> tuple[bool, Any]:
    origin = get_origin(annotation)
    if origin is Union or origin is types.UnionType:
        args = [arg for arg in get_args(annotation) if arg is not type(None)]
        if len(args) == 1:
            return True, args[0]
    return False, annotation


def _literal_choices(annotation: Any) -> list[str] | None:
    if get_origin(annotation) is Literal:
        return list(get_args(annotation))
    return None


def _is_string_list_type(annotation: Any) -> bool:
    return get_origin(annotation) is list and get_args(annotation) == (str,)


def _is_string_or_string_list_union(annotation: Any) -> bool:
    origin = get_origin(annotation)
    if origin not in (Union, types.UnionType):
        return False
    non_none_args = [arg for arg in get_args(annotation) if arg is not type(None)]
    if len(non_none_args) != 2:
        return False
    has_str = any(arg is str for arg in non_none_args)
    has_str_list = any(_is_string_list_type(arg) for arg in non_none_args)
    return has_str and has_str_list


def _build_serializer_field(
    *,
    name: str,
    annotation: Any,
    field_info: FieldInfo | None,
) -> serializers.Field:
    optional, inner = _is_optional(annotation)
    inner, annotated_info = _unwrap_annotated(inner)
    field_info = field_info or annotated_info

    help_text = field_info.description if field_info is not None else None

    if _is_string_or_string_list_union(annotation):
        value_kwargs: dict[str, Any] = {
            "required": not optional and type(None) not in get_args(annotation),
            "allow_null": True,
            "help_text": help_text,
        }
        return StringOrStringListField(**value_kwargs)
    default = serializers.empty
    if field_info is not None and not field_info.is_required():
        if field_info.default_factory is not None:
            default = field_info.default_factory()  # type: ignore[misc]
        else:
            default = field_info.default

    required = not optional and default is serializers.empty

    literal_choices = _literal_choices(inner)
    origin = get_origin(inner)

    if origin is dict:
        key_type, value_type = get_args(inner)
        if key_type is str and isinstance(value_type, type) and issubclass(value_type, BaseModel):
            child = pydantic_model_to_serializer(value_type, class_name=f"{value_type.__name__}Serializer")
            kwargs: dict[str, Any] = {
                "required": required,
                "allow_null": optional,
                "help_text": help_text,
            }
            if default is not serializers.empty:
                kwargs["default"] = default
            return serializers.DictField(child=child(), **kwargs)

    if isinstance(inner, type) and issubclass(inner, Enum) and not issubclass(inner, bool):
        enum_kwargs: dict[str, Any] = {
            "choices": sorted(member.value for member in inner),
            "required": required,
            "allow_null": optional,
            "help_text": help_text,
        }
        if default is not serializers.empty:
            enum_kwargs["default"] = default
        return serializers.ChoiceField(**enum_kwargs)

    if isinstance(inner, type) and issubclass(inner, BaseModel):
        nested = pydantic_model_to_serializer(inner, class_name=f"{inner.__name__}Serializer")
        nested_kwargs: dict[str, Any] = {
            "required": required,
            "allow_null": optional,
            "help_text": help_text,
        }
        if default is not serializers.empty:
            nested_kwargs["default"] = default
        return nested(**nested_kwargs)

    if inner is bool:
        bool_kwargs: dict[str, Any] = {
            "required": required,
            "allow_null": optional,
            "help_text": help_text,
        }
        if default is not serializers.empty:
            bool_kwargs["default"] = default
        return serializers.BooleanField(**bool_kwargs)

    if inner is int:
        min_value: int | None = None
        max_value: int | None = None
        if field_info is not None:
            for constraint in field_info.metadata:
                ge = getattr(constraint, "ge", None)
                le = getattr(constraint, "le", None)
                if ge is not None:
                    min_value = int(ge)
                if le is not None:
                    max_value = int(le)
        int_kwargs: dict[str, Any] = {
            "required": required,
            "allow_null": optional,
            "help_text": help_text,
        }
        if default is not serializers.empty:
            int_kwargs["default"] = default
        if min_value is not None:
            int_kwargs["min_value"] = min_value
        if max_value is not None:
            int_kwargs["max_value"] = max_value
        return serializers.IntegerField(**int_kwargs)

    if inner is str or literal_choices is not None:
        if literal_choices is not None:
            choice_kwargs: dict[str, Any] = {
                "choices": sorted(literal_choices),
                "required": required,
                "allow_null": optional,
                "help_text": help_text,
            }
            if default is not serializers.empty:
                choice_kwargs["default"] = default
            return serializers.ChoiceField(**choice_kwargs)
        char_kwargs: dict[str, Any] = {
            "required": required,
            "allow_null": optional,
            "help_text": help_text,
        }
        if default is not serializers.empty:
            char_kwargs["default"] = default
        return serializers.CharField(**char_kwargs)

    if inner in (str, list, dict):
        return serializers.JSONField(
            required=required,
            allow_null=optional,
            help_text=help_text,
        )

    json_kwargs: dict[str, Any] = {
        "required": required,
        "allow_null": optional,
        "help_text": help_text,
    }
    if default is not serializers.empty:
        json_kwargs["default"] = default
    return serializers.JSONField(**json_kwargs)


def pydantic_model_to_serializer(
    model: type[BaseModel],
    *,
    class_name: str | None = None,
) -> type[serializers.Serializer]:
    cached = _SERIALIZER_CACHE.get(model)
    if cached is not None:
        if class_name is None or cached.__name__ == class_name:
            return cached

    declared_fields: dict[str, serializers.Field] = {}
    for name, field_info in model.model_fields.items():
        declared_fields[name] = _build_serializer_field(
            name=name,
            annotation=field_info.annotation,
            field_info=field_info,
        )

    serializer_name = class_name or f"{model.__name__}Serializer"
    serializer_cls = type(serializer_name, (serializers.Serializer,), declared_fields)
    if class_name is None or serializer_cls.__name__ == (class_name or f"{model.__name__}Serializer"):
        _SERIALIZER_CACHE[model] = serializer_cls
    return serializer_cls
