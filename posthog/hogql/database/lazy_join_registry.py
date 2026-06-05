from collections.abc import Callable
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from posthog.hogql import ast
    from posthog.hogql.context import HogQLContext
    from posthog.hogql.database.models import LazyJoinToAdd

# A lazy-join resolver builds the JOIN ``ast.JoinExpr`` for a lazy join from plain data —
# the LazyJoin's ``from_field``/``to_field``/``resolver_params`` — plus the runtime
# resolution context and the query node. Resolvers are keyed by a string tag so a
# ``LazyJoin`` can describe its join declaratively (a tag + params) instead of carrying a
# Python closure, which is what makes a built ``Database`` serializable and cacheable.
LazyJoinResolver = Callable[["LazyJoinToAdd", "HogQLContext", "ast.SelectQuery"], "ast.JoinExpr"]

_RESOLVERS: dict[str, LazyJoinResolver] = {}


def register_lazy_join_resolver(name: str) -> Callable[[LazyJoinResolver], LazyJoinResolver]:
    def _register(resolver: LazyJoinResolver) -> LazyJoinResolver:
        if name in _RESOLVERS and _RESOLVERS[name] is not resolver:
            raise ValueError(f"Lazy join resolver {name!r} is already registered")
        _RESOLVERS[name] = resolver
        return resolver

    return _register


def get_lazy_join_resolver(name: str) -> LazyJoinResolver:
    try:
        return _RESOLVERS[name]
    except KeyError:
        raise ValueError(f"Unknown lazy join resolver {name!r}. Is its module imported?") from None
