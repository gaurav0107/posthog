from products.dashboards.backend.widget_specs.openapi import (
    WIDGET_BATCH_ADD_OPENAPI_HELP,
    WIDGET_CONFIG_SERIALIZERS,
    AddDashboardWidgetRequestOpenApi,
    DashboardPatchTileOpenApiSerializer,
    DashboardPatchWidgetOpenApiSerializer,
    DashboardWidgetConfigField,
    DashboardWidgetConfigOpenApi,
    PatchedDashboardOpenApiSerializer,
    WidgetCatalogEntryOpenApi,
    WidgetCatalogResponseSerializer,
)

__all__ = [
    "AddDashboardWidgetRequestOpenApi",
    "DashboardPatchTileOpenApiSerializer",
    "DashboardPatchWidgetOpenApiSerializer",
    "DashboardWidgetConfigField",
    "DashboardWidgetConfigOpenApi",
    "PatchedDashboardOpenApiSerializer",
    "WidgetCatalogEntryOpenApi",
    "WidgetCatalogResponseSerializer",
    "WIDGET_BATCH_ADD_OPENAPI_HELP",
    "WIDGET_CONFIG_SERIALIZERS",
    *[serializer.__name__ for serializer in WIDGET_CONFIG_SERIALIZERS.values()],
]

for _serializer in WIDGET_CONFIG_SERIALIZERS.values():
    globals()[_serializer.__name__] = _serializer
