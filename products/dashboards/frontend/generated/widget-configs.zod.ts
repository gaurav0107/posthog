/**
 * Auto-generated Zod schemas for dashboard widget configs from the Django OpenAPI schema.
 * To regenerate: hogli build:openapi
 *
 * PostHog API
 * OpenAPI spec version: 1.0.0
 */
import * as zod from 'zod'

export const codegenErrorTrackingListWidgetConfigResponseLimitDefault = 10
export const codegenErrorTrackingListWidgetConfigResponseLimitMax = 25

export const codegenErrorTrackingListWidgetConfigResponseOrderByDefault = `occurrences`
export const codegenErrorTrackingListWidgetConfigResponseOrderDirectionDefault = `DESC`
export const codegenErrorTrackingListWidgetConfigResponseStatusDefault = `active`

export const CodegenErrorTrackingListWidgetConfigResponse = /* @__PURE__ */ zod.object({
    dateRange: zod
        .union([
            zod.object({
                date_from: zod
                    .union([
                        zod
                            .enum(['-14d', '-1h', '-24h', '-30d', '-3h', '-7d', '-90d'])
                            .describe(
                                '\* `-14d` - -14d\n\* `-1h` - -1h\n\* `-24h` - -24h\n\* `-30d` - -30d\n\* `-3h` - -3h\n\* `-7d` - -7d\n\* `-90d` - -90d'
                            ),
                        zod.null(),
                    ])
                    .optional(),
            }),
            zod.null(),
        ])
        .optional(),
    filterTestAccounts: zod.boolean().nullish(),
    widgetFilters: zod
        .record(
            zod.string(),
            zod.object({
                filterId: zod.string(),
                propertyName: zod.string(),
                optionId: zod.string(),
                operator: zod
                    .enum([
                        'between',
                        'exact',
                        'flag_evaluates_to',
                        'gt',
                        'gte',
                        'icontains',
                        'icontains_multi',
                        'in',
                        'is_cleaned_path_exact',
                        'is_date_after',
                        'is_date_before',
                        'is_date_exact',
                        'is_not',
                        'is_not_set',
                        'is_set',
                        'lt',
                        'lte',
                        'max',
                        'min',
                        'not_between',
                        'not_icontains',
                        'not_icontains_multi',
                        'not_in',
                        'not_regex',
                        'regex',
                        'semver_caret',
                        'semver_eq',
                        'semver_gt',
                        'semver_gte',
                        'semver_lt',
                        'semver_lte',
                        'semver_neq',
                        'semver_tilde',
                        'semver_wildcard',
                    ])
                    .describe(
                        '\* `between` - between\n\* `exact` - exact\n\* `flag_evaluates_to` - flag_evaluates_to\n\* `gt` - gt\n\* `gte` - gte\n\* `icontains` - icontains\n\* `icontains_multi` - icontains_multi\n\* `in` - in\n\* `is_cleaned_path_exact` - is_cleaned_path_exact\n\* `is_date_after` - is_date_after\n\* `is_date_before` - is_date_before\n\* `is_date_exact` - is_date_exact\n\* `is_not` - is_not\n\* `is_not_set` - is_not_set\n\* `is_set` - is_set\n\* `lt` - lt\n\* `lte` - lte\n\* `max` - max\n\* `min` - min\n\* `not_between` - not_between\n\* `not_icontains` - not_icontains\n\* `not_icontains_multi` - not_icontains_multi\n\* `not_in` - not_in\n\* `not_regex` - not_regex\n\* `regex` - regex\n\* `semver_caret` - semver_caret\n\* `semver_eq` - semver_eq\n\* `semver_gt` - semver_gt\n\* `semver_gte` - semver_gte\n\* `semver_lt` - semver_lt\n\* `semver_lte` - semver_lte\n\* `semver_neq` - semver_neq\n\* `semver_tilde` - semver_tilde\n\* `semver_wildcard` - semver_wildcard'
                    ),
                value: zod.union([zod.string(), zod.array(zod.string()), zod.null()]).optional(),
            })
        )
        .nullish(),
    limit: zod
        .number()
        .min(1)
        .max(codegenErrorTrackingListWidgetConfigResponseLimitMax)
        .default(codegenErrorTrackingListWidgetConfigResponseLimitDefault)
        .describe('Maximum number of issues to return.'),
    orderBy: zod
        .enum(['last_seen', 'first_seen', 'occurrences', 'users', 'sessions'])
        .describe(
            '\* `last_seen` - last_seen\n\* `first_seen` - first_seen\n\* `occurrences` - occurrences\n\* `users` - users\n\* `sessions` - sessions'
        )
        .default(codegenErrorTrackingListWidgetConfigResponseOrderByDefault)
        .describe(
            'Issue ranking column.\n\n\* `first_seen` - first_seen\n\* `last_seen` - last_seen\n\* `occurrences` - occurrences\n\* `sessions` - sessions\n\* `users` - users'
        ),
    orderDirection: zod
        .enum(['ASC', 'DESC'])
        .describe('\* `ASC` - ASC\n\* `DESC` - DESC')
        .default(codegenErrorTrackingListWidgetConfigResponseOrderDirectionDefault)
        .describe('Sort direction for orderBy.\n\n\* `ASC` - ASC\n\* `DESC` - DESC'),
    status: zod
        .enum(['archived', 'active', 'resolved', 'pending_release', 'suppressed', 'all'])
        .describe(
            '\* `archived` - archived\n\* `active` - active\n\* `resolved` - resolved\n\* `pending_release` - pending_release\n\* `suppressed` - suppressed\n\* `all` - all'
        )
        .default(codegenErrorTrackingListWidgetConfigResponseStatusDefault)
        .describe(
            'Issue status filter.\n\n\* `active` - active\n\* `all` - all\n\* `archived` - archived\n\* `pending_release` - pending_release\n\* `resolved` - resolved\n\* `suppressed` - suppressed'
        ),
    assignee: zod
        .union([
            zod.object({
                id: zod.unknown(),
                type: zod.enum(['user', 'role']).describe('\* `user` - user\n\* `role` - role'),
            }),
            zod.null(),
        ])
        .optional()
        .describe('Filter by assignee ({type: user|role, id}). Omit for any assignee.'),
})

export const codegenSessionReplayListWidgetConfigResponseLimitDefault = 10
export const codegenSessionReplayListWidgetConfigResponseLimitMax = 25

export const codegenSessionReplayListWidgetConfigResponseOrderByDefault = `start_time`
export const codegenSessionReplayListWidgetConfigResponseOrderDirectionDefault = `DESC`

export const CodegenSessionReplayListWidgetConfigResponse = /* @__PURE__ */ zod.object({
    dateRange: zod
        .union([
            zod.object({
                date_from: zod
                    .union([
                        zod
                            .enum(['-14d', '-1h', '-24h', '-30d', '-3h', '-7d', '-90d'])
                            .describe(
                                '\* `-14d` - -14d\n\* `-1h` - -1h\n\* `-24h` - -24h\n\* `-30d` - -30d\n\* `-3h` - -3h\n\* `-7d` - -7d\n\* `-90d` - -90d'
                            ),
                        zod.null(),
                    ])
                    .optional(),
            }),
            zod.null(),
        ])
        .optional(),
    filterTestAccounts: zod.boolean().nullish(),
    widgetFilters: zod
        .record(
            zod.string(),
            zod.object({
                filterId: zod.string(),
                propertyName: zod.string(),
                optionId: zod.string(),
                operator: zod
                    .enum([
                        'between',
                        'exact',
                        'flag_evaluates_to',
                        'gt',
                        'gte',
                        'icontains',
                        'icontains_multi',
                        'in',
                        'is_cleaned_path_exact',
                        'is_date_after',
                        'is_date_before',
                        'is_date_exact',
                        'is_not',
                        'is_not_set',
                        'is_set',
                        'lt',
                        'lte',
                        'max',
                        'min',
                        'not_between',
                        'not_icontains',
                        'not_icontains_multi',
                        'not_in',
                        'not_regex',
                        'regex',
                        'semver_caret',
                        'semver_eq',
                        'semver_gt',
                        'semver_gte',
                        'semver_lt',
                        'semver_lte',
                        'semver_neq',
                        'semver_tilde',
                        'semver_wildcard',
                    ])
                    .describe(
                        '\* `between` - between\n\* `exact` - exact\n\* `flag_evaluates_to` - flag_evaluates_to\n\* `gt` - gt\n\* `gte` - gte\n\* `icontains` - icontains\n\* `icontains_multi` - icontains_multi\n\* `in` - in\n\* `is_cleaned_path_exact` - is_cleaned_path_exact\n\* `is_date_after` - is_date_after\n\* `is_date_before` - is_date_before\n\* `is_date_exact` - is_date_exact\n\* `is_not` - is_not\n\* `is_not_set` - is_not_set\n\* `is_set` - is_set\n\* `lt` - lt\n\* `lte` - lte\n\* `max` - max\n\* `min` - min\n\* `not_between` - not_between\n\* `not_icontains` - not_icontains\n\* `not_icontains_multi` - not_icontains_multi\n\* `not_in` - not_in\n\* `not_regex` - not_regex\n\* `regex` - regex\n\* `semver_caret` - semver_caret\n\* `semver_eq` - semver_eq\n\* `semver_gt` - semver_gt\n\* `semver_gte` - semver_gte\n\* `semver_lt` - semver_lt\n\* `semver_lte` - semver_lte\n\* `semver_neq` - semver_neq\n\* `semver_tilde` - semver_tilde\n\* `semver_wildcard` - semver_wildcard'
                    ),
                value: zod.union([zod.string(), zod.array(zod.string()), zod.null()]).optional(),
            })
        )
        .nullish(),
    limit: zod
        .number()
        .min(1)
        .max(codegenSessionReplayListWidgetConfigResponseLimitMax)
        .default(codegenSessionReplayListWidgetConfigResponseLimitDefault)
        .describe('Maximum number of recordings to return.'),
    orderBy: zod
        .enum(['activity_score', 'click_count', 'console_error_count', 'duration', 'recording_duration', 'start_time'])
        .describe(
            '\* `activity_score` - activity_score\n\* `click_count` - click_count\n\* `console_error_count` - console_error_count\n\* `duration` - duration\n\* `recording_duration` - recording_duration\n\* `start_time` - start_time'
        )
        .default(codegenSessionReplayListWidgetConfigResponseOrderByDefault)
        .describe(
            'Recording ranking column.\n\n\* `activity_score` - activity_score\n\* `click_count` - click_count\n\* `console_error_count` - console_error_count\n\* `duration` - duration\n\* `recording_duration` - recording_duration\n\* `start_time` - start_time'
        ),
    orderDirection: zod
        .enum(['ASC', 'DESC'])
        .describe('\* `ASC` - ASC\n\* `DESC` - DESC')
        .default(codegenSessionReplayListWidgetConfigResponseOrderDirectionDefault)
        .describe('Sort direction for orderBy.\n\n\* `ASC` - ASC\n\* `DESC` - DESC'),
})
