"""Models of the data service's public API v1, generated from openapi-v1.json.

Do not edit: `make sdk-models` writes this file (scripts/sdk_models.py). Unknown fields are kept and an enum
accepts values added within v1, so a newer service does not break this SDK.
"""

# contract sha256: 80d4cb2ad7c4d814bd5f8412881db8ff486945ce95647bc0eee4fccbbd9dbcf1
# ruff: noqa: E501

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

__all__ = ['AccessExplainOut', 'AccountIdp', 'AccountOut', 'AccountSession', 'AccountSessionOut', 'AlertOut', 'AlertStatus', 'Alerts', 'AssignedTagOut', 'AuditEvents', 'AuditIngestOut', 'BundleEntryOut', 'BundleGrantIn', 'BundleTargetOut', 'BundleVolumeIn', 'CatalogBindingInfo', 'CatalogBindingList', 'CatalogBindingUpdate', 'CatalogCreate', 'CatalogGrantsOut', 'CatalogInfo', 'CatalogList', 'CatalogScope', 'CatalogUpdate', 'ChangeIn', 'ChartSpec', 'CheckOut', 'ClassificationSuggestionOut', 'ClassificationSuggestions', 'ClassificationUpdate', 'ColumnInfo', 'ColumnQualityOut', 'ColumnRef', 'ColumnSchema', 'ColumnStatsOut', 'ColumnTagEvent', 'ColumnTagHistory', 'ComputeProfileAdmin', 'ComputeProfileInfo', 'ComputeProfilesBind', 'ComputeProfilesOut', 'ConfigComputeProfile', 'ConfigInfo', 'ConflictingMaskOut', 'ContractListItem', 'ContractOut', 'ContractPut', 'ContractStatusOut', 'CoverageEntry', 'DashboardImport', 'DashboardImported', 'DashboardIn', 'DashboardList', 'DashboardOut', 'DashboardUpdate', 'DashboardWidgetList', 'DashboardWidgetResult', 'DatabricksCoverage', 'DbcNotebookOut', 'DbtImportOut', 'DbtPackageVersionOut', 'DbtPackageVersions', 'DeadLetterOut', 'DeadLetters', 'Definition', 'Deliveries', 'DeliveryOut', 'DependencyFindingOut', 'DependencyFindingsOut', 'DependencyNoteOut', 'DeploymentIn', 'DeploymentOut', 'DeploymentValidateIn', 'DeploymentValidateOut', 'DestinationOut', 'DestinationWrite', 'DestroyOut', 'DetectionRunOut', 'DigestOut', 'DigestWorkspace', 'DriftOut', 'EmailTarget', 'EnvironmentExceptions', 'EnvironmentFindings', 'EnvironmentInfo', 'EnvironmentLock', 'EnvironmentLog', 'EnvironmentRef', 'EnvironmentSave', 'ErrorInfo', 'EventDetail', 'EventOut', 'ExceptionIn', 'ExceptionInfo', 'ExecutedRows', 'ExplainMaskOut', 'ExplainOut', 'ExplainRowFilterOut', 'ExportCheck', 'ExternalPolicyMove', 'ExternalPolicyMoveIn', 'FileUsageList', 'FileUsageOut', 'FlightSqlHost', 'FromDbt', 'GatewayAuditOut', 'GitCredentialOut', 'GitOAuthComplete', 'GitOAuthStartOut', 'GitProviderOut', 'GitProviders', 'GitToken', 'Given', 'GlossaryImport', 'GlossaryTermCreate', 'GlossaryTermHistory', 'GlossaryTermStatus', 'GlossaryTermUpdate', 'GlossaryTerms', 'GovernanceChange', 'GovernanceChanges', 'GrantJobOut', 'GrantOut', 'GroupInfo', 'Groups', 'HistoryEntry', 'HistoryEntryList', 'IdentityRemovedOut', 'ImpactItemOut', 'ImpactOut', 'ImportDataset', 'ImportOut', 'ImportPage', 'ImportSql', 'ImportWidget', 'InactiveOut', 'InboxItem', 'InboxOut', 'IngestLedgerItem', 'IngestLedgerList', 'IngestLedgerSummary', 'IngestOut', 'ItemChangeOut', 'JobBuilderCheckIn', 'JobBuilderCheckOut', 'JobBuilderExportIn', 'JobBuilderExportOut', 'JobBuilderImportIn', 'JobBuilderImportOut', 'JobBuilderJobOut', 'JobEventPending', 'JobEventTriggerOut', 'JobEventTypeOut', 'JobForEachOut', 'JobGrantIn', 'JobGrantOut', 'JobInfo', 'JobList', 'JobPermissionsIn', 'JobPermissionsOut', 'JobRunEventOut', 'JobRunInfo', 'JobRunList', 'JobRunStatsOut', 'JobTaskOut', 'JobTaskRunInfo', 'JobUpdate', 'JobsConsentComplete', 'JobsConsentStartOut', 'JobsDeployOut', 'JobsIdentityOut', 'JobsProblemOut', 'JobsRevokedOut', 'JobsSummaryOut', 'LastDeliveryOut', 'LastReadOut', 'LastRefresh', 'Limits', 'LimitsOut', 'LineageColumnChangeOut', 'LineageColumnEdgeOut', 'LineageEdgeOut', 'LineageGraphOut', 'LineageJobOut', 'LineageJobSqlOut', 'LineageNodeOut', 'LineageStatusOut', 'LineageTableColumnOut', 'LineageTableOut', 'LinkOut', 'Maintenance', 'MaskChangeOut', 'MaskConflictOut', 'MaskOut', 'MaskedSource', 'MeOut', 'MoveReason', 'MovedGrant', 'MyGitCredentials', 'MySecrets', 'NodeQualityOut', 'NotificationsOut', 'OneOffJobRunCreate', 'OneOffJobRunInfo', 'OperatorMetric', 'OwnerOut', 'PageIn', 'PageOut', 'PermissionsChangeItem', 'PermissionsInfo', 'PermissionsOut', 'PermissionsUpdate', 'PreviewOut', 'PrincipalIn', 'PrincipalOut', 'PrivilegeAssignment', 'PrivilegeExplainOut', 'ProducerCreate', 'ProducerCreatedOut', 'ProducerOut', 'Producers', 'ProfileOut', 'ProfileSummaryOut', 'ProjectActionEstimateOut', 'ProjectActionOut', 'ProjectActionResult', 'ProjectActionRun', 'ProjectActions', 'ProjectBranchCreate', 'ProjectBranchGitOut', 'ProjectBranchName', 'ProjectBranchOut', 'ProjectCommit', 'ProjectCommitCreate', 'ProjectCommitOut', 'ProjectCreate', 'ProjectCreated', 'ProjectDbcImportOut', 'ProjectDbtEdge', 'ProjectDbtGraph', 'ProjectDbtNode', 'ProjectDetail', 'ProjectDiff', 'ProjectDiffOut', 'ProjectDocsTicket', 'ProjectEnvironments', 'ProjectExplainOut', 'ProjectFileCreate', 'ProjectFileOut', 'ProjectFileSave', 'ProjectFiles', 'ProjectGrantIn', 'ProjectGrantOut', 'ProjectHead', 'ProjectHistory', 'ProjectInfo', 'ProjectLastRun', 'ProjectList', 'ProjectParamOut', 'ProjectPermissionsOut', 'ProjectPermissionsSet', 'ProjectPullOut', 'ProjectRunArtifact', 'ProjectRunInfo', 'ProjectRunList', 'ProjectScaffoldOut', 'ProjectTreeEntry', 'ProjectUpdate', 'ProjectUpdated', 'PropertyOut', 'QualityRunCreate', 'QualityRuns', 'QualitySummary', 'QueryEngine', 'QueryEngines', 'QueryItemOut', 'QueryOut', 'QueryStatsOut', 'ReasonOut', 'RecentOut', 'RefreshRun', 'RefreshSource', 'RefreshedStatus', 'RefreshedTableIn', 'RefreshedTableInfo', 'RefreshedTableList', 'RemoteBranch', 'RemoteBranches', 'RemovedOut', 'ResultManifest', 'ResultPage', 'RowFilterOut', 'RuleOut', 'RunAsGrantOut', 'RunCatalogScope', 'RunCatalogScopeInfo', 'RunNow', 'RunOut', 'RunScopeCapIn', 'RunScopeCapOut', 'RunSummaryOut', 'SampleColumn', 'SampleInfo', 'SampleQuestion', 'SavedChartIn', 'SavedChartList', 'SavedChartOut', 'SavedChartUpdate', 'SavedQueryIn', 'SavedQueryList', 'SavedQueryOut', 'SavedQueryUpdate', 'Schedule', 'SchemaCreate', 'SchemaInfo', 'SchemaList', 'SearchGroup', 'SearchHit', 'SearchOut', 'SearchResults', 'SearchTable', 'SearchTerm', 'SecretExplainOut', 'SecretGrantIn', 'SecretGrantOut', 'SecretOut', 'SecretPermissionsOut', 'SecretPermissionsUpdate', 'SecretRewrapOut', 'SecretScopeCreate', 'SecretScopeOut', 'SecretScopes', 'SecretUseOut', 'SecretValue', 'Secrets', 'SelectAdminMissing', 'SelectBackfillOut', 'SelectCatalog', 'SelectCoverageOut', 'SelectMissing', 'SessionPackages', 'SessionPip', 'ShortSecretOut', 'ShortSecrets', 'SlaOut', 'SnapshotInfo', 'SnapshotList', 'SourceQualityOut', 'SpaceColumn', 'SpaceImport', 'SpaceImported', 'SpaceIn', 'SpaceList', 'SpaceOut', 'SpaceSummary', 'SpaceTable', 'SpaceTerm', 'SpaceUpdate', 'SparkOut', 'SqeOut', 'SqlAlertEvaluationList', 'SqlAlertEvaluationOut', 'SqlAlertIn', 'SqlAlertList', 'SqlAlertOut', 'SqlAlertUpdate', 'SqlEndpoint', 'SqlEndpointAuth', 'StatementColumn', 'StatementExecute', 'StatementExplain', 'StatementFailure', 'StatementInfo', 'StatementSubmit', 'StatementTranspile', 'StorageLocationGrant', 'StorageLocationGrantInfo', 'StorageLocationIn', 'StorageLocationInfo', 'StorageLocationList', 'StorageLocationPatch', 'StorageLocationPermissions', 'StorageLocationPermissionsUpdate', 'StorageNotificationsOut', 'StrayOut', 'StraysOut', 'StraysRemove', 'SubjectEraseOut', 'SubjectExportOut', 'SuggestionOut', 'SuggestionSourceOut', 'SuggestionsApply', 'SuggestionsOut', 'SystemComputeProfileOut', 'SystemJobRunOut', 'SystemKernelOut', 'SystemOut', 'SystemRunOut', 'SystemTagOut', 'TableAbout', 'TableAccess', 'TableContracts', 'TableInfo', 'TableLineageCounts', 'TableList', 'TableOverview', 'TableSummary', 'TableTermOut', 'TableTerms', 'TableWriter', 'TagOnColumnOut', 'TagOut', 'TagsOut', 'TemplateOut', 'TemplateRepoChange', 'TemplateRepoCreate', 'TemplateRepoOut', 'TemplateRepos', 'TemplateTypeOut', 'TemplatesOut', 'TermOut', 'TermVersionOut', 'TestOut', 'TranspileOut', 'TranspileReason', 'TranspiledStatement', 'TrustedQuery', 'TrustedResult', 'TrustedRun', 'Unmapped', 'Upload', 'UploadFromProject', 'UploadFromVolume', 'UploadLoad', 'Uploads', 'UpstreamProblemOut', 'UpstreamProblemsOut', 'VerificationOut', 'VerificationRun', 'VerifyOut', 'VerifyStartedOut', 'ViewInfo', 'ViewList', 'ViewRepresentation', 'VolumeCreate', 'VolumeCredentialsRequest', 'VolumeCredentialsResponse', 'VolumeExplanation', 'VolumeFile', 'VolumeFiles', 'VolumeGrant', 'VolumeGrantInfo', 'VolumeImportIn', 'VolumeImportOut', 'VolumeImportReport', 'VolumeInfo', 'VolumePermissions', 'VolumePermissionsUpdate', 'Volumes', 'WidgetIn', 'WidgetOut', 'WidgetPlace', 'WidgetRun', 'WidgetUpdate', 'WorkspaceCatalogCreate', 'WorkspaceCatalogInfo', 'WorkspaceCatalogList', 'WorkspaceComputeProfiles', 'WorkspaceCreate', 'WorkspaceInfo', 'WorkspaceJobInfo', 'WorkspaceJobList', 'WorkspaceJobRunInfo', 'WorkspaceJobRunList', 'WorkspaceJobStats', 'WorkspaceList', 'WorkspaceStorageOut', 'WorkspaceSummaryOut', 'WorkspaceUpdate']


class _Model(BaseModel):
    model_config = ConfigDict(extra="allow", populate_by_name=True)


class AccessExplainOut(_Model):
    user: str
    namespace: str
    table: str
    privilege: str
    readable: bool
    reasons: list[ReasonOut]
    summary: str
    privileges: list[PrivilegeExplainOut] | None = None
    masks: list[ExplainMaskOut] | None = None
    row_filter: ExplainRowFilterOut | None = None
    last_read: LastReadOut | None = None


class AccountIdp(_Model):
    alias: str
    display_name: str | None = None


class AccountOut(_Model):
    "The account page: who the person is (CIDP's ``me``), their live sessions and their run-as grants.\n``client_id`` is the client the password page sends the person back to (``ui_client_id``); the UI adds its own\n``/data/account`` as ``redirect_uri``. ``jobs_client_id`` names the grant whose ``jobs`` this service fills."

    sub: str
    username: str
    display_name: str | None = None
    federated: bool
    idp: AccountIdp | None = None
    groups: list[str]
    password_set: bool
    totp_enrolled: bool
    session: AccountSession | None = None
    password_change_url: str | None = None
    sessions: list[AccountSessionOut]
    run_as_grants: list[RunAsGrantOut]
    client_id: str
    jobs_client_id: str


class AccountSession(_Model):
    sid: str
    started_at: datetime
    expires_at: datetime


class AccountSessionOut(_Model):
    "One live browser session of the person (``/account/v1/sessions``)."

    sid: str
    current: bool
    started_at: datetime
    last_seen_at: datetime
    expires_at: datetime
    idp: str | None = None
    clients: list[str]


class AlertOut(_Model):
    id: str
    rule: str
    severity: str
    workspace: str | None
    actor: str | None
    summary: dict[str, Any]
    count: int
    first_seen_at: datetime
    last_seen_at: datetime
    status: str
    acked_at: datetime | None
    acked_by: str | None
    resolved_at: datetime | None
    resolved_by: str | None
    version: int
    runbook: str


class AlertStatus(_Model):
    "The new status (acknowledged or resolved) and the version read."

    status: Literal['acknowledged', 'resolved'] | str
    version: int


class Alerts(_Model):
    items: list[AlertOut]


class AssignedTagOut(_Model):
    "A tag of the portal's store as it reaches the object or one of its columns (data-tag-inheritance TI-3): its\nown, or inherited from the table, schema or catalog, the nearest value winning. Never enforced: no engine reads\nthe store (TI-4), so its mask does not apply here; the tags SQE applies are in `tags`."

    column: str | None = None
    tag: str = Field(description="The catalog's tag by its bare name")
    value: str | None = None
    source: Literal['column', 'table', 'schema', 'catalog'] | str = Field(description='Where the tag is assigned')
    mask_type: str | None = Field(default=None, description="The tag's mask, which would apply if an engine enforced it")
    enforcement: Literal['not_enforced'] | str = Field(default='not_enforced', description="Assignments in the portal's store classify; no engine reads them yet")


class AuditEvents(_Model):
    items: list[EventOut]
    next_cursor: str | None = None
    window_start_at: datetime
    window_end_at: datetime


class AuditIngestOut(_Model):
    received: int
    accepted: int
    duplicates: int
    skipped: int


class BundleEntryOut(_Model):
    kind: str
    action: str
    object: str
    group: str | None = None
    privilege: str | None = None
    reason: str | None = None
    status: int | None = None
    code: str | None = None


class BundleGrantIn(_Model):
    principal: str
    securable: str
    privilege: str = Field(description="dbx-migrator's neutral privilege: read, write, manage, …")
    inherited: bool = Field(default=False)


class BundleTargetOut(_Model):
    name: str
    default: bool = Field(default=False)
    mode: str | None = None


class BundleVolumeIn(_Model):
    ref: str
    volume_type: str = Field(description='MANAGED is imported; EXTERNAL is reported')


class CatalogBindingInfo(_Model):
    workspace: str
    binding: Literal['read_write', 'read_only'] | str


class CatalogBindingList(_Model):
    items: list[CatalogBindingInfo]
    next_cursor: str | None = None


class CatalogBindingUpdate(_Model):
    binding: Literal['read_write', 'read_only'] | str


class CatalogCreate(_Model):
    "A catalog outside a workspace, as in a Unity metastore: open, or isolated with its bindings."

    name: str
    owner_group: str = Field(description='A group, never a person')
    comment: str | None = None
    storage_location: str | None = Field(default=None, description="A registered storage location's name")
    isolation: Literal['open', 'isolated'] | str = Field(default='open')
    bindings: list[CatalogBindingInfo] | None = None


class CatalogGrantsOut(_Model):
    "Every grant across a catalog, its schemas, tables and views (OpenSpec change data-catalog-grants-list)."

    catalog: str
    items: list[GrantOut]


class CatalogInfo(_Model):
    name: str
    isolation: Literal['open', 'isolated'] | str
    comment: str | None = None
    owner_group: str | None = None
    home_workspace: str | None = None
    location: str | None = None
    storage_location: str | None = None
    bindings: list[CatalogBindingInfo]


class CatalogList(_Model):
    items: list[CatalogInfo]
    next_cursor: str | None = None


class CatalogScope(_Model):
    "``bindings`` (the default), ``narrow`` (a subset of the bindings; a list keeps each binding's mode), ``listed``\n(catalogs outside the bindings, each with a mode) or ``grants`` (every catalog the person's grants reach)."

    mode: Literal['bindings', 'narrow', 'listed', 'grants'] | str = Field(default='bindings')
    catalogs: dict[str, Literal['read_write', 'read_only'] | str] | list[str] | None = None


class CatalogUpdate(_Model):
    isolation: Literal['open', 'isolated'] | str | None = None
    comment: str | None = None


class ChangeIn(_Model):
    op: Literal['grant', 'revoke', 'transfer', 'clear_owner', 'forget', 'mask', 'unmask', 'row_filter', 'clear_row_filter', 'tag_define', 'tag_drop', 'tag_mask', 'tag_unmask', 'tag_row_filter', 'tag_clear_row_filter'] | str
    namespace: str | None = None
    table: str | None = None
    group: str | None = None
    privilege: str | None = None
    column: str | None = None
    mask_type: str | None = None
    expression: str | None = None
    groups: list[str] | None = None
    except_groups: list[str] | None = None
    tag: str | None = None
    description: str | None = None
    allowed_values: list[str] | None = None


class ChartSpec(_Model):
    "What a chart draws, as the notebooks' charts say it (``table-chart.ts`` ``ChartSpec``); no unknown key."

    kind: Literal['bar', 'line', 'area', 'pie', 'scatter', 'counter'] | str
    x: str = Field(description="The column of the x axis (a pie's slices); a counter may leave it empty")
    series: list[str] = Field(description='The value columns, one series each, by name')
    agg: Literal['sum', 'avg', 'count', 'min', 'max', 'none'] | str | None = Field(default=None, description='How the rows of one x value become one point; none plots every row. Left out: sum')
    group: str | None = Field(default=None, description='A column whose values split the first series into several')
    stacked: bool | None = None
    horizontal: bool | None = None


class CheckOut(_Model):
    key: str
    name: str | None
    column: str | None
    kind: str
    metric: str | None
    dimension: str | None
    severity: str
    unit: str
    operator: str
    expected: str
    actual: float | None
    outcome: str
    error_kind: str | None
    elapsed_ms: int


class ClassificationSuggestionOut(_Model):
    column: str
    current: str
    suggested: str
    sources: list[SuggestionSourceOut]


class ClassificationSuggestions(_Model):
    items: list[ClassificationSuggestionOut]


class ClassificationUpdate(_Model):
    "``None`` clears a level (the column falls back to the table, the table to the service default)."

    table: str | None = None
    columns: dict[str, str | None] | None = None


class ColumnInfo(_Model):
    name: str
    type_text: str
    nullable: bool
    comment: str | None = None
    classification: str
    classification_explicit: bool = Field(default=False)


class ColumnQualityOut(_Model):
    "A column's checks in the latest run of each source (DL-7): the worst outcome, the source that gave it and, for a\nfailed or warned check, its failing row count."

    column: str
    status: Literal['passed', 'warning', 'failed', 'error'] | str
    source: Literal['contract', 'dbt'] | str
    failures: int | None = None


class ColumnRef(_Model):
    catalog: str | None = Field(default=None, description="One of the workspace's catalogs. None on a create: the home catalog; on an update: the catalog of the term's link to this column (422 link_catalog_ambiguous when it links it in several), else the home catalog")
    namespace: str
    table: str
    column: str


class ColumnSchema(_Model):
    name: str
    type: str


class ColumnStatsOut(_Model):
    "Counts only, never a value: also shown for personal columns (the profile computes them for every column)."

    nulls: int | None
    null_pct: float | None
    distinct: int | None


class ColumnTagEvent(_Model):
    changed_at: datetime
    actor: str | None
    action: Literal['set', 'clear'] | str
    tags: list[str]
    values: dict[str, str]
    every: bool
    masking_policy: str | None


class ColumnTagHistory(_Model):
    items: list[ColumnTagEvent]
    next_cursor: str | None = None


class ComputeProfileAdmin(_Model):
    "A declared profile on the system page: its state, how it stops and the workspaces bound to it."

    name: str
    label: str
    size: Literal['small', 'large'] | str
    state: Literal['running', 'stopping', 'stopped', 'starting', 'failed'] | str
    controlled: bool
    idle_minutes: int
    max_running: int
    workspaces: list[str]
    default_of: list[str]


class ComputeProfileInfo(_Model):
    "A profile a workspace may use. Never its address or how it is stopped."

    name: str
    label: str
    size: Literal['small', 'large'] | str
    state: Literal['running', 'stopping', 'stopped', 'starting', 'failed'] | str
    default: bool


class ComputeProfilesBind(_Model):
    "The workspace's profiles; ``default`` is one of them and goes where nothing names a profile."

    profiles: list[str]
    default: str


class ComputeProfilesOut(_Model):
    profiles: list[ComputeProfileAdmin]


class ConfigComputeProfile(_Model):
    "A SQL warehouse the caller may use: a compute profile bound to a workspace they can see."

    name: str
    label: str
    size: Literal['small', 'large'] | str
    flight_sql: FlightSqlHost | None = None


class ConfigInfo(_Model):
    api_version: str
    service_version: str
    issuer: str
    client_id: str
    audience: str
    polaris_uri: str | None
    polaris_realm: str
    object_store_uri: str | None
    object_store_path_style: bool
    trino_uri: str | None = None
    flight_sql_uri: str | None = None
    capabilities: list[str]
    service_versions: dict[str, str] = Field(default={})
    run_catalog_scope: RunCatalogScope | None = None
    sql_endpoints: list[SqlEndpoint] = Field(default=[])
    outputs_origin: str | None = None
    compute_profiles: list[ConfigComputeProfile] = Field(default=[])


class ConflictingMaskOut(_Model):
    "One of a column's masks of different types: the column's own (`source` as on a mask) or a tag's."

    mask_type: str
    source: Literal['explicit', 'unity', 'personal', 'tag'] | str
    tag: str | None = Field(default=None, description='The tag whose mask this is, named as in `tags`')
    applies_to_me: bool


class ContractListItem(_Model):
    id: str
    namespace: str
    table: str
    status: str
    version: int
    updated_at: datetime
    latest_run: RunSummaryOut | None
    owner_group: str | None = None
    owner_source: Literal['contract', 'table', 'workspace'] | str | None = None


class ContractOut(_Model):
    id: str
    namespace: str
    table: str
    yaml: str
    version: int
    status: str
    transitions: list[str] = Field(default=[])
    sla: list[SlaOut] = Field(default=[])
    odcs_id: str
    odcs_version: str
    owner_group: str | None
    updated_at: datetime
    updated_by: str
    properties: list[PropertyOut]
    table_rules: list[RuleOut]
    checks: int
    not_checked: int
    warnings: list[str]
    dbt_import: DbtImportOut | None = Field(default=None, description='Set on the answer to an import from dbt')


class ContractPut(_Model):
    "The contract as ODCS YAML, ``from_schema`` to draft one from the table's columns and classification (only\nwhen the table has none), or ``from_dbt`` to build it from a dbt model (with ``version``: import again, replacing\nonly what came from dbt). ``version`` is the version read: without it the table must have no contract yet (409\n``conflict`` otherwise); with it the contract must still be at that version (409 ``conflict`` otherwise)."

    yaml: str | None = None
    from_schema: bool = Field(default=False)
    from_dbt: FromDbt | None = None
    version: int | None = None


class ContractStatusOut(_Model):
    "The table's contract and its last full run, for the table header (OpenSpec change data-table-contract-status)."

    status: str
    version: int
    run_status: str | None
    score: float | None
    passed: int | None
    total: int | None
    run_at: datetime | None
    contract_changed: bool


class CoverageEntry(_Model):
    area: Literal['statement', 'spark', 'dataframe', 'delta_table', 'dbutils', 'magic', 'task', 'trigger', 'resource'] | str
    name: str
    status: Literal['supported', 'mapped', 'refused'] | str
    engine: Literal['sqe', 'spark'] | str | None = None
    runs_in: Literal['notebook', 'script'] | str | None = None
    note: str = Field(default='')
    codes: list[str] = Field(default=[])
    sql: str | None = None


class DashboardImport(_Model):
    name: str
    description: str = Field(default='')
    folder: str = Field(default='', description='The folder of the saved queries it makes')
    pages: list[ImportPage]
    datasets: list[ImportDataset] | None = None
    widgets: list[ImportWidget] | None = None
    filters: list[Definition] | None = None


class DashboardImported(_Model):
    dashboard: DashboardOut
    saved_query_ids: list[str] = Field(description='The saved queries made of the datasets, in their order')
    unmapped: list[Unmapped] = Field(description='Widgets that are now a table of their query, with source_spec kept')


class DashboardIn(_Model):
    name: str
    description: str = Field(default='')
    shared: bool = Field(default=False)
    pages: list[PageIn] | None = Field(default=None, description='Left out: one page')
    filters: list[Definition] | None = None


class DashboardList(_Model):
    items: list[DashboardOut]
    next_cursor: str | None = None


class DashboardOut(_Model):
    id: str
    name: str
    description: str
    shared: bool
    owner: str
    mine: bool
    version: int
    pages: list[PageOut]
    filters: list[Definition]
    created_at: datetime
    updated_at: datetime
    widgets: list[WidgetOut] | None = Field(default=None, description='When one dashboard is read, changed or imported')
    actions: list[str] | None = Field(default=None, description='What the caller may call next; when one dashboard is read')


class DashboardUpdate(_Model):
    "A partial update: only the fields sent change. The version edited comes in ``If-Match``."

    name: str | None = None
    description: str | None = None
    shared: bool | None = None
    pages: list[PageIn] | None = Field(default=None, description='All pages in order. A page left out is removed with its widgets')
    filters: list[Definition] | None = Field(default=None, description='All filters; [] removes them')
    layout: list[WidgetPlace] | None = Field(default=None, description='New places of widgets, saved together; the others stay')


class DashboardWidgetList(_Model):
    items: list[WidgetOut]
    next_cursor: str | None = None


class DashboardWidgetResult(_Model):
    "The rows of a widget's query, as the caller sees them, and the chart to draw of them (none: a table)."

    state: Literal['SUCCEEDED'] | str = Field(default='SUCCEEDED')
    columns: list[StatementColumn]
    rows: list[list[Any]]
    row_count: int
    truncated: bool
    row_cap: int
    elapsed_ms: int
    engine: str
    ran_as: str | None = None
    bytes_scanned: int | None = None
    chart: ChartSpec | None = Field(default=None, description="The saved query's chart as it is now")


class DatabricksCoverage(_Model):
    "Not paged: a fixed list of the release that answers."

    items: list[CoverageEntry]


class DbcNotebookOut(_Model):
    source: str = Field(description="The notebook's name in the archive")
    path: str = Field(description='The project path it is written to')
    language: Literal['python', 'sql', 'scala', 'r'] | str
    cells: int
    state: Literal['written', 'skipped'] | str = Field(description='`skipped`: the project already had a file at that path')


class DbtImportOut(_Model):
    "Where an import from dbt came from (data-contracts-gap D5)."

    run: str
    project: str
    model: str = Field(description="The model's unique_id")
    dropped: list[str] = Field(description='Columns dbt lists that the table does not have; left out')


class DbtPackageVersionOut(_Model):
    "A dbt package version a run asked for (data-dbt-packages): what it is, and from when a run can use it."

    id: str
    kind: Literal['hub', 'git'] | str
    package: str
    version: str
    sha256: str
    size: int
    first_seen_at: datetime
    published_at: datetime | None
    usable_at: datetime
    approved_at: datetime | None
    usable: bool


class DbtPackageVersions(_Model):
    enabled: bool
    items: list[DbtPackageVersionOut]


class DeadLetterOut(_Model):
    id: str
    subscriber: str
    topic: str
    event_id: str
    type: str
    workspace: str | None
    error: str
    attempts: int
    status: Literal['parked', 'retry', 'delivered'] | str
    created_at: datetime
    updated_at: datetime
    event: dict[str, Any]


class DeadLetters(_Model):
    items: list[DeadLetterOut]


class Definition(_Model):
    "One parameter as a saved query keeps it and a request sends it."

    name: str
    type: Literal['string', 'integer', 'decimal', 'boolean', 'date', 'timestamp', 'dropdown', 'multiselect'] | str = Field(default='string')
    label: str = Field(default='')
    choices: list[str] | None = None
    default: str | int | bool | list[str] | None = None


class Deliveries(_Model):
    items: list[DeliveryOut]


class DeliveryOut(_Model):
    id: str
    event_id: str
    type: str
    job: str | None
    job_run: str | None
    number: int | None
    rule: str | None
    target: str
    kind: str
    status: Literal['pending', 'delivered', 'parked', 'refused'] | str
    attempts: int
    outcome_code: str | None
    created_at: datetime
    updated_at: datetime
    delivered_at: datetime | None


class DependencyFindingOut(_Model):
    "A known vulnerability in a package a dependency file names (data-environments E9)."

    file: str
    line: int
    package: str
    version: str = Field(description='The pinned or locked version, else the range')
    advisory: str
    aliases: list[str] = Field(default=[])
    severity: Literal['low', 'medium', 'high', 'critical'] | str
    summary: str = Field(default='')
    fixed: list[str] = Field(default=[], description='The versions that fix it')
    certain: bool = Field(description='False: only some versions the range allows have it')
    excepted: bool = Field(default=False, description='An exception of the project accepts it for now')
    blocking: bool = Field(description='A lock, a deploy or a build with it is refused')


class DependencyFindingsOut(_Model):
    items: list[DependencyFindingOut] = Field(default=[])
    notes: list[DependencyNoteOut] = Field(default=[])
    unavailable: str | None = None


class DependencyNoteOut(_Model):
    file: str
    line: int
    message: str


class DeploymentIn(_Model):
    branch: str | None = Field(default=None, description='Development target source branch')
    target: str | None = None
    plan_digest: str | None = None


class DeploymentOut(_Model):
    "How the project's jobs deploy (B1, B5): the targets the default branch's project file declares, the one chosen\nfor this project (None: the file's default), the one that applies, and whether the jobs were destroyed."

    commit: str | None = None
    file: str | None = None
    targets: list[BundleTargetOut] = Field(default=[])
    chosen: str | None = None
    target: str | None = None
    destroyed_at: datetime | None = None
    destroyed_by: str | None = None
    updated_by: str | None = None
    updated_at: datetime | None = None
    deployed: list[str] = Field(default=[])
    deployed_at: datetime | None = None
    deployed_by: str | None = None
    deployed_target: str | None = None
    errors: list[JobsProblemOut] = Field(default=[])


class DeploymentValidateIn(_Model):
    target: str | None = None
    branch: str | None = None


class DeploymentValidateOut(_Model):
    "A dry run (B6): what deploying would do, or the problems (with file and line) that stop it. Nothing changes."

    commit: str | None = None
    branch: str
    file: str | None = None
    targets: list[BundleTargetOut] = Field(default=[])
    target: str | None = None
    deployed: list[str] = Field(default=[])
    changed: list[str] = Field(default=[])
    undeployed: list[str] = Field(default=[])
    errors: list[JobsProblemOut] = Field(default=[])
    warnings: list[JobsProblemOut] = Field(default=[])
    resources: list[BundleEntryOut] = Field(default=[])
    plan_digest: str | None = None


class DestinationOut(_Model):
    id: str
    name: str
    kind: Literal['webhook', 'slack', 'teams', 'email'] | str
    host: str | None
    header_name: str | None
    recipients: list[str] | None
    audit_alerts: bool
    owner_group: str
    owner_source: Literal['set', 'workspace'] | str
    created_by: str
    created_at: datetime
    updated_at: datetime
    version: int
    used_by: list[str]
    last_delivery: LastDeliveryOut | None = None


class DestinationWrite(_Model):
    "A destination: its name and kind are fixed once created (jobs name it). On an update a missing ``url`` or\n``header_value`` keeps the stored one; ``version`` is the one read (a stale one is 409)."

    name: str
    kind: Literal['webhook', 'slack', 'teams', 'email'] | str
    url: str | None = None
    header_name: str | None = None
    header_value: str | None = None
    clear_header: bool = Field(default=False)
    recipients: list[str] | None = None
    audit_alerts: bool = Field(default=False)
    owner_group: str | None = None
    version: int | None = None


class DestroyOut(_Model):
    target: str | None = None
    undeployed: list[str]
    cancelled: int


class DetectionRunOut(_Model):
    findings: int


class DigestOut(_Model):
    days: int
    window_start_at: datetime
    window_end_at: datetime
    workspaces: list[DigestWorkspace]


class DigestWorkspace(_Model):
    workspace: str
    accesses: int
    failed: int
    exports: int
    rows_exported: int
    changes: int
    people: int
    alerts_opened: int
    alerts_resolved: int
    top_people: list[dict[str, Any]]


class DriftOut(_Model):
    drift: bool
    removed: list[dict[str, Any]]
    changed: list[dict[str, Any]]
    added: list[dict[str, Any]]


class EmailTarget(_Model):
    email: str


class EnvironmentExceptions(_Model):
    items: list[ExceptionInfo]


class EnvironmentFindings(_Model):
    items: list[DependencyFindingOut]
    notes: list[DependencyNoteOut] = Field(description='What was not checked, and why')
    unavailable: str | None = Field(default=None, description='Why nothing could be checked')
    advisories_refreshed_at: datetime | None = None


class EnvironmentInfo(_Model):
    environment_key: str | None = Field(description="Its name in project.yml; null for the project's own")
    requirements: str = Field(description='The path of its requirements.txt')
    lock: str = Field(description='The path of its lock')
    lock_sha: str | None = Field(default=None, description="The lock file's sha: `base_sha` of the next lock")
    lock_hash: str | None = Field(default=None, description="Of the lock's packages; a run records it")
    state: Literal['unlocked', 'invalid', 'locked', 'queued', 'building', 'ready', 'failed', 'evicted'] | str = Field(description='`locked`: no image was asked for yet, or this deployment builds none')
    stale: bool = Field(default=False, description='requirements.txt asks for something the lock does not have')
    packages: int | None = None
    size_bytes: int | None = Field(default=None, description='What the packages add to the runner image')
    error: str | None = None
    updated_at: datetime | None = None


class EnvironmentLock(_Model):
    branch: str
    environment_key: str | None = None
    base_sha: str | None = Field(default=None, description='Current requirements.lock SHA, null for a new file')


class EnvironmentLog(_Model):
    state: Literal['unlocked', 'invalid', 'locked', 'queued', 'building', 'ready', 'failed', 'evicted'] | str
    log: str


class EnvironmentRef(_Model):
    branch: str
    environment_key: str | None = None


class EnvironmentSave(_Model):
    branch: str
    kernel_id: str = Field(description='Your kernel, as `sessions` names it')


class ErrorInfo(_Model):
    "Every error: a stable code, a message for people, details where the code has them, and the request id."

    code: str
    message: str
    details: dict[str, Any] | None = None
    request_id: str | None = None


class EventDetail(_Model):
    "One event with the whole shown statement and the engine records it links to (A2, A3.3)."

    seq: int
    occurred_at: datetime
    activity: str
    outcome: str
    actor: str | None
    workspace: str | None
    src_ip: str | None = None
    peer_ip: str | None = None
    target: dict[str, Any]
    attributes: dict[str, Any]
    actor_engine_user: bool = Field(default=False)
    tables: list[str] | None = None
    statement: str | None = None
    statement_cut: bool = Field(default=False)
    statement_truncated: bool = Field(default=False)
    tables_unknown: bool = Field(default=False)
    literals_stripped: bool = Field(default=False)
    redactions: dict[str, int] | None = None
    linked: list[EventOut] | None = None


class EventOut(_Model):
    seq: int
    occurred_at: datetime
    activity: str
    outcome: str
    actor: str | None
    workspace: str | None
    src_ip: str | None = None
    peer_ip: str | None = None
    target: dict[str, Any]
    attributes: dict[str, Any]
    actor_engine_user: bool = Field(default=False)
    tables: list[str] | None = None
    statement: str | None = None
    statement_cut: bool = Field(default=False)


class ExceptionIn(_Model):
    package: str
    advisory: str
    reason: str
    days: int


class ExceptionInfo(_Model):
    exception_id: str
    package: str
    advisory: str
    reason: str
    expires_at: datetime
    expired: bool
    created_by: str
    created_at: datetime


class ExecutedRows(_Model):
    "The rows of a statement its caller just ran, with the engine's counters per operator (SQE only; null when the\nengine sent none, as where a row filter applies). Dashboards and trusted queries do not carry them."

    state: Literal['SUCCEEDED'] | str = Field(default='SUCCEEDED')
    columns: list[StatementColumn]
    rows: list[list[Any]]
    row_count: int
    truncated: bool
    row_cap: int
    elapsed_ms: int
    engine: str
    ran_as: str | None = None
    bytes_scanned: int | None = None
    operators: list[OperatorMetric] | None = None


class ExplainMaskOut(_Model):
    "One column mask (explicit, unity, personal or tag) evaluated for the explained person (VPFDATA-762)."

    column: str
    mask_type: str
    source: Literal['explicit', 'unity', 'personal', 'tag'] | str
    tag: str | None = None
    except_groups: list[str]
    applies: bool


class ExplainOut(_Model):
    plan: str


class ExplainRowFilterOut(_Model):
    "The table or tag row filter evaluated for the explained person (VPFDATA-762)."

    expression: str
    groups: list[str]
    except_groups: list[str]
    applies: bool
    source: Literal['portal', 'unity', 'tag'] | str = Field(default='portal')
    tag: str | None = None


class ExportCheck(_Model):
    "The system tables' last exported audit row against the chain (data-system-tables ST-5). ``matches`` is None\nwhen the chain no longer holds that seq (purged)."

    seq: int | None
    hash: str | None
    matches: bool | None


class ExternalPolicyMove(_Model):
    "What a Ranger policy outside the portal becomes. ``movable`` is true only when the catalog's access stays exactly\nthe same; otherwise ``reasons`` says why not. ``digest`` names the policy as it was read; the move takes it."

    policy_id: int
    policy: str
    movable: bool
    digest: str
    grants: list[MovedGrant]
    reasons: list[MoveReason]


class ExternalPolicyMoveIn(_Model):
    digest: str = Field(description="The preview's ``digest``: a policy changed since is not moved")


class FileUsageList(_Model):
    items: list[FileUsageOut]
    next_cursor: str | None = None


class FileUsageOut(_Model):
    "A deployed job's task that runs a file of the project (data-file-job-usage F1): the path as deployed, the job and\ntask, the task's action, whether it is a for_each task's nested task, and whether the job is enabled."

    path: str
    job: str
    task: str
    action: str | None
    for_each: bool = Field(default=False)
    enabled: bool


class FlightSqlHost(_Model):
    "Where an outside client reaches a profile's Flight SQL (CP5-1): the published host, never an internal one."

    public_host: str
    port: int


class FromDbt(_Model):
    "Build the contract from a dbt model (data-contracts-gap D5). ``run``: a dbt run of a project the caller may\nsee; none: the newest succeeded one whose manifest has a model for the table. ``model``: a unique_id or a name;\nnone: the model that builds the table."

    run: str | None = None
    model: str | None = None


class GatewayAuditOut(_Model):
    accepted: int


class GitCredentialOut(_Model):
    host: str
    type: str
    provider: str | None
    username: str | None
    status: str
    updated_at: datetime
    last_used_at: datetime | None


class GitOAuthComplete(_Model):
    "The code and state the provider sent back to the UI."

    code: str
    state: str


class GitOAuthStartOut(_Model):
    authorize_url: str


class GitProviderOut(_Model):
    provider: str
    host: str


class GitProviders(_Model):
    items: list[GitProviderOut]


class GitToken(_Model):
    "A personal access token for the host, and the user name it belongs to where the host needs one."

    token: str
    username: str | None = None


class Given(_Model):
    "A definition with the value to run with (``None``: the default)."

    name: str
    type: Literal['string', 'integer', 'decimal', 'boolean', 'date', 'timestamp', 'dropdown', 'multiselect'] | str = Field(default='string')
    label: str = Field(default='')
    choices: list[str] | None = None
    default: str | int | bool | list[str] | None = None
    value: str | int | bool | list[str] | None = None


class GlossaryImport(_Model):
    "Terms as YAML or CSV, as the export writes them; matched by name, links the steward cannot read are dropped."

    format: Literal['yaml', 'csv'] | str
    content: str


class GlossaryTermCreate(_Model):
    "A new term: its name (unique in the workspace, case and spacing ignored), definition, synonyms, an optional\nfilter expression, the owning group and the columns it describes (``catalog``, ``namespace``, ``table``,\n``column``, each one the steward can read; ``catalog`` is one of the workspace's, none for the home catalog; a new\nlink into a catalog bound read-only is 403 ``catalog_read_only``)."

    name: str
    definition: str = Field(default='')
    synonyms: list[str] | None = None
    filter_expression: str | None = None
    owner_group: str | None = None
    columns: list[ColumnRef] | None = None


class GlossaryTermHistory(_Model):
    items: list[TermVersionOut]


class GlossaryTermStatus(_Model):
    "Move the term to ``draft``, ``accepted`` or ``retired`` from the ``version`` read (409 when stale or the move\nis not allowed)."

    status: Literal['draft', 'accepted', 'retired'] | str
    version: int


class GlossaryTermUpdate(_Model):
    "The whole term, with the ``version`` read (409 ``conflict`` when it changed since). A link without ``catalog``\nkeeps the catalog of the term's link to that column (422 ``link_catalog_ambiguous`` when the term links it in\nseveral catalogs: name them), and is the home catalog's when the term does not link it yet."

    name: str
    definition: str = Field(default='')
    synonyms: list[str] | None = None
    filter_expression: str | None = None
    owner_group: str | None = None
    columns: list[ColumnRef] | None = None
    version: int


class GlossaryTerms(_Model):
    items: list[TermOut]


class GovernanceChange(_Model):
    "One change: a grant, a revoke, an owner, a column mask, a row filter, or a governed tag of the catalog with its\nmask and row filter (``tag_*``, neither ``schema`` nor ``table``). ``schema`` and ``table`` name the securable\n(neither: the catalog)."

    op: Literal['grant', 'revoke', 'transfer', 'clear_owner', 'forget', 'mask', 'unmask', 'row_filter', 'clear_row_filter', 'tag_define', 'tag_drop', 'tag_mask', 'tag_unmask', 'tag_row_filter', 'tag_clear_row_filter'] | str
    schema_: str | None = Field(default=None, alias='schema')
    table: str | None = None
    group: str | None = None
    privilege: str | None = None
    column: str | None = None
    mask_type: str | None = None
    expression: str | None = None
    groups: list[str] | None = None
    except_groups: list[str] | None = None
    tag: str | None = None
    description: str | None = None
    allowed_values: list[str] | None = Field(default=None, description="tag_define: the values the tag may take, in order; omitted keeps the tag's list, [] clears it")


class GovernanceChanges(_Model):
    changes: list[GovernanceChange]


class GrantJobOut(_Model):
    "A deployed job that runs as the person (``run_as: owner``); the UI links it."

    workspace: str
    project: str
    job: str
    enabled: bool
    disabled_reason: str | None = None


class GrantOut(_Model):
    namespace: str | None
    table: str | None
    kind: str
    group: str
    privilege: str
    granted_by: str
    granted_at: datetime
    active: bool
    missing: str | None
    source: str = Field(default='portal')


class GroupInfo(_Model):
    name: str
    level: str
    parent: str | None
    mine: bool


class Groups(_Model):
    "The portal's ``GET /api/groups`` shape, which the portal SDK's group picker reads (not ``{items}``)."

    groups: list[GroupInfo]
    prefixes: dict[str, str]
    default_owner_group: str


class HistoryEntry(_Model):
    id: str
    sql: str
    catalog: str
    schema_name: str | None
    status: str
    row_count: int
    elapsed_ms: int
    engine: str
    started_at: datetime


class HistoryEntryList(_Model):
    items: list[HistoryEntry]
    next_cursor: str | None = None


class IdentityRemovedOut(_Model):
    "What the deprovision removed. ``found`` is false when nothing of the person this service made was left (or the\nname is someone else's): no Ranger or Polaris call changed anything, and a second call answers the same way.\n``record_removed`` can still be true then: the sync row of a name whose Ranger user someone else made."

    found: bool
    roles_removed: list[str]
    principal_removed: bool
    ranger_user_removed: bool
    record_removed: bool


class ImpactItemOut(_Model):
    workspace: str | None
    namespace: str
    table: str
    depth: int
    columns: list[str]
    owner_group: str | None
    quality: NodeQualityOut | None


class ImpactOut(_Model):
    column: str | None
    items: list[ImpactItemOut]
    hidden: int
    external: int
    truncated: bool


class ImportDataset(_Model):
    key: str = Field(description='What the widgets call it; unique in the document')
    name: str
    sql: str = Field(description='As it must run here: the import translates nothing')
    parameters: list[Definition] | None = None


class ImportOut(_Model):
    created: int
    updated: int
    dropped_links: list[str]


class ImportPage(_Model):
    name: str


class ImportSql(_Model):
    title: str
    sql: str = Field(description='As it must run here: the import translates nothing')
    parameters: list[Definition] | None = None


class ImportWidget(_Model):
    x: int = Field(default=0)
    y: int = Field(default=0)
    w: int = Field(default=6)
    h: int = Field(default=4)
    page: int = Field(default=0, description="The page's place in pages, from 0")
    kind: str = Field(description='bar, line, area, pie, scatter, counter, table or text; any other kind becomes a table and is listed under unmapped')
    title: str = Field(default='')
    dataset: str | None = Field(default=None, description='The key of its dataset; every kind but text')
    chart: dict[str, Any] | None = Field(default=None, description="The chart's spec without its kind: x, series, agg, group, …")
    text: str = Field(default='')
    source_spec: dict[str, Any] | None = Field(default=None, description='The original widget, kept as it is')


class InactiveOut(_Model):
    namespace: str | None
    table: str | None
    group: str
    privilege: str
    missing: str


class InboxItem(_Model):
    contract_id: str | None
    source: Literal['contract', 'dbt'] | str = Field(default='contract')
    namespace: str
    table: str
    run_id: str
    check_key: str
    name: str | None
    column: str | None
    metric: str
    severity: str
    outcome: str
    error_kind: str | None
    expected: str
    operator: str
    actual: float | None
    unit: str
    opened_at: datetime
    last_passed_at: datetime | None
    last_run_at: datetime
    contract_changed: bool
    downstream_tables: int = Field(default=0)
    recent: list[RecentOut] = Field(default=[])


class InboxOut(_Model):
    owner_group: str | None
    items: list[InboxItem]
    downstream_total: int = Field(default=0)
    downstream_truncated: bool = Field(default=False)


class IngestLedgerItem(_Model):
    "One file version the task saw. ``path`` (inside the volume) only for a caller who may read the volume."

    id: str
    state: str = Field(description='One of pending, loaded, failed, skipped')
    reason: str | None = Field(default=None, description='Why it failed or was skipped: a code (scan_refused, too_large, …)')
    attempts: int
    rows: int | None
    snapshot_id: str | None
    size_bytes: int
    modified_at: datetime | None
    created_at: datetime
    updated_at: datetime
    path: str | None = Field(default=None, description='Inside the volume; null unless the caller holds READ VOLUME on it')
    actions: list[str] | None = Field(default=None, description='What the caller may call on it next: retry')


class IngestLedgerList(_Model):
    items: list[IngestLedgerItem]
    next_cursor: str | None = None


class IngestLedgerSummary(_Model):
    "The ledger as a whole: what the list pages through, counted (as ``WorkspaceJobStats`` beside its list)."

    counts: dict[str, int] = Field(description='Files per state')
    volume: str | None = Field(default=None, description="The task's volume, when its parameters name it without a run")
    table: str | None = None
    paths_visible: bool = Field(description='The caller may read the volume, so each item carries its path')
    max_attempts: int = Field(description='Tries a failed file gets before only a retry by hand loads it')


class IngestOut(_Model):
    accepted: int
    duplicates: int


class ItemChangeOut(_Model):
    resource: str
    group: str
    added: list[str]
    removed: list[str]


class JobBuilderCheckIn(_Model):
    branch: str
    file: str
    text: str
    target: str | None = None


class JobBuilderCheckOut(_Model):
    file: str
    target: str | None = None
    targets: list[str] = Field(default=[])
    errors: list[JobsProblemOut] = Field(default=[])
    warnings: list[JobsProblemOut] = Field(default=[])
    jobs: list[JobBuilderJobOut] = Field(default=[])
    event_types: list[JobEventTypeOut] | None = None


class JobBuilderExportIn(_Model):
    branch: str
    file: str
    text: str
    target: str | None = None
    job: str
    format: Literal['json', 'bundle'] | str = Field(default='json')


class JobBuilderExportOut(_Model):
    job: str
    format: str
    text: str
    warnings: list[str] = Field(default=[])


class JobBuilderImportIn(_Model):
    text: str
    name: str | None = None
    strip_prefix: str | None = None


class JobBuilderImportOut(_Model):
    name: str
    job: dict[str, Any] | None
    settings: dict[str, Any] | None
    errors: list[JobsProblemOut] = Field(default=[])
    warnings: list[JobsProblemOut] = Field(default=[])


class JobBuilderJobOut(_Model):
    name: str
    display_name: str | None
    task_graph: list[JobTaskOut]
    schedule: str | None
    timezone: str | None
    triggers: list[str]
    next_fires: list[datetime]


class JobEventPending(_Model):
    "Events matched and not fired yet (the debounce or the cap): how many, since when, the last one's time."

    events: int
    since_at: datetime | None
    last_event_at: datetime | None


class JobEventTriggerOut(_Model):
    "An event trigger as deployed (data-job-event-triggers E1): the event type, the filter on its data, Databricks'\ndebounce, and whether it is paused."

    type: str
    filter: dict[str, Any]
    min_time_between_triggers_seconds: int
    wait_after_last_change_seconds: int
    paused: bool


class JobEventTypeOut(_Model):
    "An event type a trigger may name (data-job-event-triggers E1), short, and the fields its filter may use."

    type: str
    fields_: list[str] = Field(alias='fields')


class JobForEachOut(_Model):
    "A for_each task's loop (data-job-for-each): its inputs as written and the nested task it runs."

    inputs: str
    concurrency: int
    task_key: str
    action: str | None
    path: str | None
    run_job: str | None
    query: str | None = None
    dialect: str | None = None
    engine: str | None = None
    table: str | None = None
    operations: list[str] | None = None
    max_retries: int = Field(default=0)
    min_retry_interval_millis: int = Field(default=0)
    retry_on_timeout: bool = Field(default=False)
    timeout_seconds: int | None = None


class JobGrantIn(_Model):
    group: str
    privilege: str


class JobGrantOut(_Model):
    group: str
    privilege: str
    source: str
    granted_by: str
    granted_at: datetime


class JobInfo(_Model):
    name: str
    description: str | None
    run_as: str
    owner: str
    deployed: bool
    enabled: bool
    disabled_reason: str | None
    schedule: str | None
    timezone: str | None
    triggers: list[str]
    tasks: int
    consecutive_failures: int = Field(default=0)
    commit_sha: str | None = None
    target: str | None = Field(default=None, description='The bundle target it was deployed from')
    event_trigger: JobEventTriggerOut | None = None
    deployed_at: datetime | None = None
    next_fire_at: datetime | None
    last_run: JobRunInfo | None
    recent_runs: list[JobRunInfo] | None = Field(default=None, description="Its last runs, newest first, each with its tasks' status: in lists, and with expand=runs (`runs` of them)")
    managed_by: str | None = Field(default=None, description='`maintenance`: an entry the portal wrote and keeps (managed table maintenance, its tag managed_by); None for a job people wrote')
    privileges: list[str] | None = Field(default=None, description="The caller's on the job; when one job is read")
    project_privileges: list[str] | None = Field(default=None, description="The caller's on its project; idem")
    actions: list[str] | None = Field(default=None, description='What the caller may call on the job next (C18.2): update, run-now, update-permissions; when one job is read')
    notifications: dict[str, Any] | None = None
    health_seconds: int | None = Field(default=None, description='Its run duration warning')
    event_pending: JobEventPending | None = None
    task_graph: list[JobTaskOut] | None = Field(default=None, description='expand=task_graph')
    stats: JobRunStatsOut | None = Field(default=None, description='expand=stats: its runs of the last `days`')
    definition_yaml: str | None = Field(default=None, description='expand=definition: as it would read in project.yml')
    latest_run: JobRunInfo | None = Field(default=None, description='expand=latest_run: its newest run that has started (not `waiting`), with its task runs and the graph it ran, as jobs_runs_get answers it; null when none has')


class JobList(_Model):
    items: list[JobInfo]
    next_cursor: str | None = None


class JobPermissionsIn(_Model):
    grants: list[JobGrantIn] | None = None


class JobPermissionsOut(_Model):
    "The job's grants (they add to what the project gives, J1), its owner (IS OWNER: whoever deployed it, J4; never\ngranted), the caller's privileges on it, and what each project privilege gives on a job."

    owner: str | None = None
    grants: list[JobGrantOut] = Field(default=[])
    privileges: list[str] = Field(default=[])
    from_project: dict[str, str] = Field(default={})


class JobRunEventOut(_Model):
    "The event that started an event-triggered run (data-job-event-triggers E4): the last one matched, its type, and\nhow many matched since the run before it (debounce and the cap gather them)."

    event: str
    type: str
    events: int
    first_event: str | None = None


class JobRunInfo(_Model):
    run_id: str
    number: int
    trigger: str
    status: str = Field(description='One of waiting, queued, running (not ended) or succeeded, failed, cancelled, skipped, expired (ended). A run moves waiting, queued, running, then to one of the ended states. `waiting`: fired while the job was at max_concurrent_runs with its queue on; it has no task runs until a slot frees, then it is `queued`. `skipped`: it never started (at the limit without a queue, the queue full or too old, the job undeployed). `expired`: the identity the job runs as was lost (the job is disabled; `error` says why). A client should treat a state it does not know as not ended.')
    commit_sha: str
    run_as: str
    identity_kind: str | None = Field(default=None, description='What run_as names: owner or service_principal')
    started_by: str | None
    repair_of: str | None = Field(default=None, description='The run this one retries')
    job_parameters: dict[str, str]
    trigger_event: JobRunEventOut | None = None
    error: str | None
    error_code: str | None = Field(default=None, description='`outcome_unknown`: a write was sent and its outcome is unknown (data-outcome-unknown); the task is never retried. Check the table before you run it again')
    created_at: datetime
    started_at: datetime | None
    finished_at: datetime | None
    task_status: dict[str, str] | None = Field(default=None, description="Each task's status at its current attempt; in the job's run list")
    tasks: list[JobTaskRunInfo] | None = Field(default=None, description='Filled when one run is read')
    task_graph: list[JobTaskOut] | None = Field(default=None, description='The graph it ran; when one run is read')
    privileges: list[str] | None = Field(default=None, description="The caller's on the job; when one run is read")
    project_privileges: list[str] | None = Field(default=None, description="The caller's on the project; idem")
    actions: list[str] | None = Field(default=None, description='What the caller may call on the run next (C18.2): cancel, retry; when one run is read')


class JobRunList(_Model):
    items: list[JobRunInfo]
    next_cursor: str | None = None


class JobRunStatsOut(_Model):
    "How a job's runs went over a period (data-jobs-run-insight I4): runs created in the last ``days`` by status, and\nthe median and 90th percentile of the time the succeeded ones took (None: none succeeded)."

    days: int
    total: int
    counts: dict[str, int]
    succeeded: int
    failed: int
    median_seconds: float | None
    p90_seconds: float | None


class JobTaskOut(_Model):
    task_key: str
    description: str | None
    depends_on: list[str]
    run_if: str
    action: str | None
    path: str | None
    run_job: str | None
    query: str | None = None
    dialect: str | None = None
    engine: str | None = None
    table: str | None = None
    operations: list[str] | None = None
    for_each: JobForEachOut | None = None
    max_retries: int = Field(default=0)
    min_retry_interval_millis: int = Field(default=0)
    retry_on_timeout: bool = Field(default=False)
    timeout_seconds: int | None = None


class JobTaskRunInfo(_Model):
    id: str | None = None
    task_key: str
    iteration: int | None = None
    input: str | None = Field(default=None, description="A for_each iteration's item as {{input}} gives it, shortened")
    attempt: int
    status: str = Field(description='One of blocked, queued, running (not ended) or succeeded, failed, upstream_failed, excluded, cancelled, timed_out, skipped (ended). `blocked`: waiting for the tasks it depends on; `queued`: ready, or waiting for a retry interval; `upstream_failed`: a task it depends on failed; `excluded`: a repair kept its earlier result; `skipped`: its run_if was not met. A client should treat a state it does not know as not ended.')
    run_id: str | None
    outcome: str | None = Field(default=None, description="A condition task's branch: true or false")
    task_values: dict[str, Any] | None = Field(default=None, description='What the task set with dbutils.jobs.taskValues')
    error: str | None
    error_code: str | None = Field(default=None, description='`outcome_unknown`: a write was sent and its outcome is unknown (data-outcome-unknown); the task is never retried. Check the table before you run it again')
    created_at: datetime | None = None
    started_at: datetime | None
    finished_at: datetime | None


class JobUpdate(_Model):
    "``enabled``: false pauses the job (no schedule or trigger fires; active runs go on), true enables it again."

    enabled: bool


class JobsConsentComplete(_Model):
    "The code and state Keycloak sent back to the UI."

    code: str
    state: str


class JobsConsentStartOut(_Model):
    url: str


class JobsDeployOut(_Model):
    "What a commit or pull on the default branch deployed from ``project.yml`` (data-jobs J1); with errors,\nnothing changed."

    commit: str
    deployed: list[str]
    changed: list[str]
    undeployed: list[str]
    errors: list[JobsProblemOut]
    warnings: list[JobsProblemOut] = Field(default=[])
    target: str | None = None
    held: list[str] = Field(default=[])
    released: list[str] = Field(default=[])
    permissions: list[str] = Field(default=[])
    permissions_withheld: list[str] = Field(default=[])


class JobsIdentityOut(_Model):
    configured: bool
    consented: bool
    consented_at: datetime | None
    last_used_at: datetime | None
    jobs: int


class JobsProblemOut(_Model):
    file: str | None = None
    path: str
    line: int | None = None
    message: str
    code: str | None = None


class JobsRevokedOut(_Model):
    stopped: int


class JobsSummaryOut(_Model):
    deployed: int
    enabled: int
    paused: int
    failing: int


class LastDeliveryOut(_Model):
    "A destination's newest delivery (data-notifications-last-delivery L1): its state and when it last changed."

    status: Literal['pending', 'delivered', 'parked', 'refused'] | str
    changed_at: datetime
    attempts: int
    outcome_code: str | None


class LastReadOut(_Model):
    "The explained person's most recent successful read of the object from the audit trail (VPFDATA-762)."

    read_at: datetime
    activity: str


class LastRefresh(_Model):
    run_id: str
    number: int
    status: str
    finished_at: datetime | None = None
    error_code: str | None = None
    error: str | None = Field(default=None, description="The failure's text; None for masked_source (it names sources)")
    masked_sources: list[MaskedSource] | None = Field(default=None, description='With error_code masked_source: each source the viewer can load, with the kinds found (a source the viewer cannot load is counted in unknown, never named)')


class Limits(_Model):
    "Kernels per person and in the workspace, never above the deployment's; null: the deployment's."

    kernels_per_person: int | None = None
    kernels_total: int | None = None


class LimitsOut(_Model):
    kernels_per_person: int
    kernels_total: int
    workspace_per_person: int | None
    workspace_total: int | None
    deployment_per_person: int
    deployment_total: int
    idle_minutes: float
    cell_timeout_seconds: int
    runs_per_person: int
    pip_offered: bool = Field(default=False)
    session_pip: bool = Field(default=False)


class LineageColumnChangeOut(_Model):
    change: Literal['added', 'dropped', 'renamed', 'type_changed'] | str
    column: str = Field(description="The column's name after the change; a dropped column's last name")
    before: str | None = Field(default=None, description='The earlier name (renamed) or type (type_changed)')
    after: str | None = Field(default=None, description='The new name (renamed) or type (type_changed)')
    changed_at: datetime | None = Field(default=None, description='When it changed if ``exact``, else the first moment it shows')
    exact: bool = Field(default=False)


class LineageColumnEdgeOut(_Model):
    source: str
    source_column: str | None
    target: str
    target_column: str | None
    type: str
    subtype: str
    masked: bool
    stale: bool
    producers: list[str] = Field(default=[])
    also_typed: list[str] = Field(default=[])
    static: bool = Field(default=False)


class LineageEdgeOut(_Model):
    source: str
    target: str
    stale: bool
    jobs: list[LineageJobOut]


class LineageGraphOut(_Model):
    root: str
    direction: str
    depth: int
    column: str | None
    nodes: list[LineageNodeOut]
    edges: list[LineageEdgeOut]
    column_edges: list[LineageColumnEdgeOut]
    truncated: bool
    hidden: int
    table: LineageTableOut | None = None


class LineageJobOut(_Model):
    id: str
    kind: str
    producer: str
    last_seen_at: datetime
    stale: bool
    complete: bool
    runs: int
    has_sql: bool = Field(default=False, description='Its SQL is kept: ``lineage_job_sql`` tells whether the caller may see it')
    run_by: str | None = None
    run_by_status: Literal['verified', 'denied', 'unchecked', 'erased'] | str | None = None


class LineageJobSqlOut(_Model):
    "The SQL of a lineage job (data-lineage-statement-sql). ``sql`` is null with ``reason`` ``not_kept`` (only SQE's\nis kept) or ``not_shown`` (not every table in it could be confirmed as readable by the caller)."

    sql: str | None = Field(default=None, description='Without comments; every value is replaced by ``?``')
    reason: Literal['not_kept', 'not_shown'] | str | None = None


class LineageNodeOut(_Model):
    id: str
    kind: Literal['table', 'view', 'hidden', 'external', 'dropped'] | str
    root: bool
    depth: int
    workspace: str | None = None
    catalog: str | None = None
    namespace: str | None = None
    table: str | None = None
    classification: str | None = None
    quality: NodeQualityOut | None = None
    last_written_at: datetime | None = None
    columns: list[str] = Field(default=[])


class LineageStatusOut(_Model):
    enabled: bool
    producers: int
    datasets: int
    edges: int
    column_edges: int
    last_event_at: datetime | None


class LineageTableColumnOut(_Model):
    name: str
    type: str


class LineageTableOut(_Model):
    "The table or view asked for, as its own catalog metadata describes it (data-lineage-table-origin): there also\nwhen no engine reported any lineage. What the metadata does not say is None."

    created_at: datetime | None = None
    created_by: Literal['sqe', 'spark'] | str | None = Field(default=None, description='The engine that created it')
    created_via: Literal['dbt'] | str | None = Field(default=None, description='dbt, when a dbt run made it on that engine')
    columns: list[LineageTableColumnOut] = Field(default=[])
    column_changes: list[LineageColumnChangeOut] = Field(default=[], description='Newest first, at most 50')


class LinkOut(_Model):
    catalog: str
    namespace: str
    table: str
    column: str
    missing: bool


class Maintenance(_Model):
    enrolled: bool
    state: str | None = Field(default=None, description='`daily` or `hourly` (a short-interval table) while enrolled; None when switched off')


class MaskChangeOut(_Model):
    name: str
    action: Literal['create', 'update', 'delete'] | str
    summary: str


class MaskConflictOut(_Model):
    "A column with masks of more than one type (data-tag-access TA-11): there is no winner. Spark refuses a\nstatement that reads the column for anyone two of the masks apply to, and so does SQE under `mask_precedence =\n\"refuse\"` (otherwise SQE applies one of them). Remove one mask, or make them the same type.\nMade past the portal (a tag set through SQE or Spark); the portal refuses it when written (409\n`mask_conflict`)."

    column: str
    masks: list[ConflictingMaskOut]
    refused_for_me: bool = Field(description='Two of the masks apply to the caller, so the column is refused to them')


class MaskOut(_Model):
    column: str
    mask_type: str
    source: Literal['explicit', 'unity', 'personal'] | str
    except_groups: list[str]
    applies_to_me: bool


class MaskedSource(_Model):
    table: str = Field(description='catalog.namespace.table')
    kinds: list[str] = Field(description='mask, row_filter, tag_mask or personal')


class MeOut(_Model):
    username: str
    email: str
    groups: list[str]
    permissions: list[str]
    mode: str


class MoveReason(_Model):
    code: Literal['disabled', 'deny', 'condition', 'labelled', 'resource', 'principal', 'delegate', 'types', 'empty', 'unknown_group', 'missing', 'shared', 'drift', 'gate', 'access'] | str
    detail: str


class MovedGrant(_Model):
    "A portal grant the policy becomes; neither ``schema`` nor ``table`` is the catalog itself."

    schema_: str | None = Field(default=None, alias='schema')
    table: str | None = None
    group: str
    privilege: str


class MyGitCredentials(_Model):
    items: list[GitCredentialOut]


class MySecrets(_Model):
    items: list[SecretOut]


class NodeQualityOut(_Model):
    status: str
    score: float | None
    run_at: datetime
    sources: list[SourceQualityOut] = Field(default=[])
    columns: list[ColumnQualityOut] = Field(default=[])


class NotificationsOut(_Model):
    operator: bool
    email: bool
    subscriber: bool
    email_domains: list[str]
    owner_groups: list[str]
    destinations: list[DestinationOut]


class OneOffJobRunCreate(_Model):
    action: str
    branch: str
    path: str
    namespace: str | None = None
    params: dict[str, Any] | None = None
    catalog: str | None = None
    catalog_scope: CatalogScope | None = None
    compute_profile: str | None = None


class OneOffJobRunInfo(_Model):
    run_id: str
    number: int
    trigger: str
    status: str = Field(description='One of waiting, queued, running (not ended) or succeeded, failed, cancelled, skipped, expired (ended). A run moves waiting, queued, running, then to one of the ended states. `waiting`: fired while the job was at max_concurrent_runs with its queue on; it has no task runs until a slot frees, then it is `queued`. `skipped`: it never started (at the limit without a queue, the queue full or too old, the job undeployed). `expired`: the identity the job runs as was lost (the job is disabled; `error` says why). A client should treat a state it does not know as not ended.')
    commit_sha: str
    run_as: str
    identity_kind: str | None = Field(default=None, description='What run_as names: owner or service_principal')
    started_by: str | None
    repair_of: str | None = Field(default=None, description='The run this one retries')
    job_parameters: dict[str, str]
    trigger_event: JobRunEventOut | None = None
    error: str | None
    error_code: str | None = Field(default=None, description='`outcome_unknown`: a write was sent and its outcome is unknown (data-outcome-unknown); the task is never retried. Check the table before you run it again')
    created_at: datetime
    started_at: datetime | None
    finished_at: datetime | None
    task_status: dict[str, str] | None = Field(default=None, description="Each task's status at its current attempt; in the job's run list")
    tasks: list[JobTaskRunInfo] | None = Field(default=None, description='Filled when one run is read')
    task_graph: list[JobTaskOut] | None = Field(default=None, description='The graph it ran; when one run is read')
    privileges: list[str] | None = Field(default=None, description="The caller's on the job; when one run is read")
    project_privileges: list[str] | None = Field(default=None, description="The caller's on the project; idem")
    actions: list[str] | None = Field(default=None, description='What the caller may call on the run next (C18.2): cancel, retry; when one run is read')
    job: str = Field(description='The one-off job created for this run')


class OperatorMetric(_Model):
    id: int
    parent: int | None = None
    name: str
    compute_ms: float | None = None
    rows: int | None = None
    bytes_scanned: int | None = None


class OwnerOut(_Model):
    group: str
    namespace: str | None
    table: str | None
    inherited: bool
    kind: Literal['group', 'user'] | str = Field(default='group')


class PageIn(_Model):
    id: str | None = Field(default=None, description="An existing page's id; left out for a new page")
    name: str


class PageOut(_Model):
    id: str
    name: str


class PermissionsChangeItem(_Model):
    principal: str
    add: list[str] | None = None
    remove: list[str] | None = None


class PermissionsInfo(_Model):
    securable_type: Literal['catalog', 'schema', 'table'] | str
    full_name: str
    owner: str | None
    owner_inherited_from: str | None = None
    privilege_assignments: list[PrivilegeAssignment]
    inherited_assignments: list[PrivilegeAssignment]
    valid_privileges: list[str]
    my_privileges: list[str]
    can_manage: bool


class PermissionsOut(_Model):
    namespace: str | None
    table: str | None
    kind: str
    owner: OwnerOut | None
    grants: list[GrantOut]
    inherited: list[GrantOut]
    valid_privileges: list[str]
    mine: list[str]
    can_manage: bool
    masks: list[MaskOut] = Field(default=[])
    row_filter: RowFilterOut | None = None
    tags: list[TagOnColumnOut] = Field(default=[])
    mask_conflicts: list[MaskConflictOut] = Field(default=[])
    assigned_tags: list[AssignedTagOut] = Field(default=[], description="The portal store's tags on the object and each column, own and inherited (not enforced)")
    system_tags: list[SystemTagOut] = Field(default=[], description='`class=<level>` of a table or view and each of its columns (read only)')


class PermissionsUpdate(_Model):
    changes: list[PermissionsChangeItem]


class PreviewOut(_Model):
    masks: list[MaskChangeOut] = Field(default=[])
    tags: list[MaskChangeOut] = Field(default=[])
    ranger: list[ItemChangeOut]
    inactive: list[InactiveOut]
    suggestions: list[ChangeIn]


class PrincipalIn(_Model):
    groups: list[str]


class PrincipalOut(_Model):
    exists: bool
    client_id: str | None = None
    username: str | None = None
    groups: list[str] = Field(default=[])
    created_by: str | None = None
    created_at: datetime | None = None
    last_used_at: datetime | None = None
    allowed_groups: list[str]
    available: bool
    cannot_run: str | None = None


class PrivilegeAssignment(_Model):
    principal: str
    privileges: list[str]
    inherited_from: str | None = Field(default=None, description='The securable it is granted on, when not this one')


class PrivilegeExplainOut(_Model):
    "Effective status of one privilege on the object for the explained person (data-who-can-access-detail)."

    privilege: str
    granted: bool
    reasons: list[ReasonOut]


class ProducerCreate(_Model):
    "A producer's name (lower case, 2 to 63 characters) and kind."

    name: str
    kind: Literal['sqe', 'spark', 'dbt', 'other'] | str


class ProducerCreatedOut(_Model):
    id: str
    name: str
    kind: str
    created_at: datetime
    revoked_at: datetime | None
    last_seen_at: datetime | None
    key: str


class ProducerOut(_Model):
    id: str
    name: str
    kind: str
    created_at: datetime
    revoked_at: datetime | None
    last_seen_at: datetime | None


class Producers(_Model):
    items: list[ProducerOut]


class ProfileOut(_Model):
    snapshot_id: int | None
    current_snapshot_id: int | None
    stale: bool
    cached: bool
    row_count: int | None
    scope: str
    scanned_rows: int | None
    columns: list[dict[str, Any]]
    elapsed_ms: int
    profiled_at: datetime


class ProfileSummaryOut(_Model):
    "The caller's latest profile of the table, for the schema table (OpenSpec change data-schema-profile-stats)."

    profiled_at: datetime
    snapshot_id: int | None
    stale: bool
    scope: str
    scanned_rows: int | None
    columns: dict[str, ColumnStatsOut]


class ProjectActionEstimateOut(_Model):
    "Pre-flight check before starting a run by hand (OpenSpec change data-long-sessions LS-2, Q3): compares the last\nfinished duration of this action in the project with the caller's remaining token lifetime, falling back to always\noffering a one-off job run for dbt actions when there is no prior duration."

    action: str
    token_seconds_left: int | None = None
    last_duration_seconds: int | None = None
    expected_to_outlive: bool
    reason: Literal['expected_duration', 'dbt_no_history'] | str | None = None
    can_run_as_job: bool
    consented: bool


class ProjectActionOut(_Model):
    id: str
    kind: str
    label: str
    permission: str
    allowed: bool
    available: bool
    reason: str | None
    selection: bool
    params: list[ProjectParamOut]


class ProjectActionResult(_Model):
    action: str
    query: QueryOut | None = Field(default=None, description='`sql.run`: the result')
    plan: str | None = Field(default=None, description='`sql.explain`: the plan')
    run: ProjectRunInfo | None = Field(default=None, description='An action that runs: the run it started')


class ProjectActionRun(_Model):
    branch: str
    path: str
    selection: str | None = None
    namespace: str | None = None
    params: dict[str, Any] | None = None
    catalog: str | None = None
    catalog_scope: CatalogScope | None = None
    run_as: Literal['owner', 'service_principal'] | str | None = None
    compute_profile: str | None = None


class ProjectActions(_Model):
    items: list[ProjectActionOut]


class ProjectBranchCreate(_Model):
    name: str
    source: str | None = None


class ProjectBranchGitOut(_Model):
    branch: str
    state: Literal['pushed', 'unchanged', 'behind', 'local'] | str = Field(description='`pushed`: its commits were sent to the new remote; `unchanged`: the remote has the same commit; `behind`: the remote has newer commits, pull them; `local`: on no remote')


class ProjectBranchName(_Model):
    branch: str


class ProjectBranchOut(_Model):
    name: str
    head_sha: str | None
    on_remote: bool
    synced_at: datetime | None


class ProjectCommit(_Model):
    sha: str
    message: str
    author: str
    committed_at: datetime


class ProjectCommitCreate(_Model):
    branch: str
    message: str


class ProjectCommitOut(_Model):
    sha: str
    jobs: JobsDeployOut | None = None
    dependencies: DependencyFindingsOut | None = Field(default=None, description="Known vulnerabilities in the branch's dependency files; none when there is nothing to say")


class ProjectCreate(_Model):
    slug: str
    name: str = Field(default='')
    description: str = Field(default='')
    owner_group: str | None = None
    git_url: str | None = None
    branch: str = Field(default='main')
    template: str | None = None


class ProjectCreated(_Model):
    id: str
    slug: str
    name: str
    description: str
    git_url: str | None
    default_branch: str
    owner_group: str | None
    privileges: list[str]
    personal: bool
    created_at: datetime
    created_by: str | None = None
    type: str = Field(default='blank')
    template: str | None = None
    last_commit: ProjectHead | None = Field(default=None, description="The default branch's head; in the list only")
    job_count: int = Field(default=0, description='Deployed jobs; in the list only')
    last_run: ProjectLastRun | None = Field(default=None, description='The latest job run or run by hand; in the list only')
    branches: list[ProjectBranchOut]
    actions: list[str] | None = Field(default=None, description='What the caller may call on the project next (C18.2); a notebook is one of its files')
    scaffold: ProjectScaffoldOut | None = None
    jobs: JobsDeployOut | None = Field(default=None, description='What a project file imported from git deployed')


class ProjectDbcImportOut(_Model):
    notebooks: list[DbcNotebookOut]
    written: int
    skipped: int


class ProjectDbtEdge(_Model):
    source: str
    target: str


class ProjectDbtGraph(_Model):
    nodes: list[ProjectDbtNode]
    edges: list[ProjectDbtEdge]
    total_nodes: int = Field(description='Every node the run has a result for, those left out included')
    truncated: bool = Field(description='More nodes than the service draws: tests are left out first')


class ProjectDbtNode(_Model):
    "One dbt node the run built or tested, with what dbt's run results say of it."

    id: str = Field(description="dbt's unique id, such as model.shop.orders")
    name: str
    kind: Literal['model', 'seed', 'snapshot', 'test', 'unit_test'] | str
    status: str = Field(description="dbt's status: success, pass, warn, fail, error or skipped")
    rows: int | None = Field(default=None, description='Rows the build wrote, when the engine said so; not for a test')
    seconds: float | None = None
    failures: int | None = Field(default=None, description='Rows a test found; only for a test')
    failing_tests: int | None = Field(default=None, description='Tests of the node that failed or could not run')
    dropped_rows: int | None = Field(default=None, description='Rows its drop expectations removed (dropped_* warn tests)')


class ProjectDetail(_Model):
    id: str
    slug: str
    name: str
    description: str
    git_url: str | None
    default_branch: str
    owner_group: str | None
    privileges: list[str]
    personal: bool
    created_at: datetime
    created_by: str | None = None
    type: str = Field(default='blank')
    template: str | None = None
    last_commit: ProjectHead | None = Field(default=None, description="The default branch's head; in the list only")
    job_count: int = Field(default=0, description='Deployed jobs; in the list only')
    last_run: ProjectLastRun | None = Field(default=None, description='The latest job run or run by hand; in the list only')
    branches: list[ProjectBranchOut]
    actions: list[str] | None = Field(default=None, description='What the caller may call on the project next (C18.2); a notebook is one of its files')


class ProjectDiff(_Model):
    items: list[ProjectDiffOut]


class ProjectDiffOut(_Model):
    path: str
    state: str
    diff: str


class ProjectDocsTicket(_Model):
    url: str = Field(description="Serves the run's docs site once, to a frame of this service or the portal, no token")
    expires_at: datetime


class ProjectEnvironments(_Model):
    items: list[EnvironmentInfo]
    sessions: list[SessionPackages] | None = Field(default=None, description='Your own kernels on the branch with packages installed for the session')
    lock_enabled: bool
    build_enabled: bool


class ProjectExplainOut(_Model):
    allowed: bool
    need: str
    via: str | None
    group: str | None
    privilege: str | None
    missing: str | None


class ProjectFileCreate(_Model):
    branch: str
    path: str
    starter: str


class ProjectFileOut(_Model):
    path: str
    branch: str
    sha: str
    state: str
    binary: bool
    large: bool
    content: str | None
    kinds: list[str]
    editor: str
    updated_by: str
    updated_at: datetime


class ProjectFileSave(_Model):
    branch: str
    path: str
    content: str
    base_sha: str | None = None


class ProjectFiles(_Model):
    items: list[ProjectTreeEntry]


class ProjectGrantIn(_Model):
    group: str
    privilege: str


class ProjectGrantOut(_Model):
    group: str
    privilege: str
    granted_by: str
    granted_at: datetime


class ProjectHead(_Model):
    sha: str
    moved_at: datetime | None = Field(default=None, description="When the default branch last moved here (commit, pull or import); not the author's time")


class ProjectHistory(_Model):
    items: list[ProjectCommit]


class ProjectInfo(_Model):
    id: str
    slug: str
    name: str
    description: str
    git_url: str | None
    default_branch: str
    owner_group: str | None
    privileges: list[str]
    personal: bool
    created_at: datetime
    created_by: str | None = None
    type: str = Field(default='blank')
    template: str | None = None
    last_commit: ProjectHead | None = Field(default=None, description="The default branch's head; in the list only")
    job_count: int = Field(default=0, description='Deployed jobs; in the list only')
    last_run: ProjectLastRun | None = Field(default=None, description='The latest job run or run by hand; in the list only')


class ProjectLastRun(_Model):
    kind: str = Field(description="`job` (a job run) or `run` (started by hand); a job task's own run counts as its job")
    run_id: str
    status: str
    started_at: datetime = Field(description='When it started, or was created when it has not started')
    job: str | None = None
    number: int | None = None
    action: str | None = None


class ProjectList(_Model):
    items: list[ProjectInfo]
    next_cursor: str | None = None


class ProjectParamOut(_Model):
    name: str
    type: str
    label: str
    default: Any | None = None
    options: list[str] = Field(default=[])


class ProjectPermissionsOut(_Model):
    owner_group: str | None
    grants: list[ProjectGrantOut]
    personal: bool = Field(default=False)


class ProjectPermissionsSet(_Model):
    grants: list[ProjectGrantIn] | None = None
    owner_group: str | None = None


class ProjectPullOut(_Model):
    updated: int
    merged: int
    conflicts: int
    removed: int
    jobs: JobsDeployOut | None = None


class ProjectRunArtifact(_Model):
    "An artifact file as the run stored it (dbt's ``manifest.json``, ``run_results.json``), sent as an attachment."


class ProjectRunInfo(_Model):
    run_id: str
    action: str
    branch: str
    path: str
    parameters: dict[str, Any]
    snapshot_sha: str | None
    draft: bool
    writing: bool
    status: str
    exit_code: int | None
    error: str | None
    summary: dict[str, Any] | None
    started_by: str
    created_at: datetime
    started_at: datetime | None
    finished_at: datetime | None
    catalog: str | None = Field(default=None, description='The catalog it started in; null: the home catalog')
    catalog_binding: str | None = None
    catalog_scope: RunCatalogScopeInfo | None = Field(default=None, description='The catalog scope sent to SQE; null with PORTAL_DATA_RUN_CATALOG_SCOPE off')
    run_as: Literal['owner', 'service_principal'] | str | None = Field(default=None, description="The job identity it ran as; null: the starter's own token (started_by)")
    identity_label: str | None = Field(default=None, description="With run_as: the username the identity's token named")
    changed: list[str] | None = Field(default=None, description='In a single run: files changed since the last successful run of the action and branch')
    artifacts: list[str] | None = Field(default=None, description='In a single run: the names of its artifacts')
    lock_hash: str | None = Field(default=None, description='The locked environment it ran in; null: the runner image')


class ProjectRunList(_Model):
    items: list[ProjectRunInfo]
    next_cursor: str | None = None


class ProjectScaffoldOut(_Model):
    template: str
    version: int
    files: list[str]
    skipped: list[str]
    open: str | None


class ProjectTreeEntry(_Model):
    path: str
    sha: str
    state: str
    binary: bool
    large: bool
    size: int
    kinds: list[str]


class ProjectUpdate(_Model):
    name: str | None = Field(default=None, description="Empty: the project's id")
    description: str | None = None
    git_url: str | None = Field(default=None, description="The new git remote, an HTTPS URL without credentials; empty removes the remote and keeps the project's commits in the service")
    default_branch: str | None = Field(default=None, description='A branch of the project; its jobs deploy from it')


class ProjectUpdated(_Model):
    id: str
    slug: str
    name: str
    description: str
    git_url: str | None
    default_branch: str
    owner_group: str | None
    privileges: list[str]
    personal: bool
    created_at: datetime
    created_by: str | None = None
    type: str = Field(default='blank')
    template: str | None = None
    last_commit: ProjectHead | None = Field(default=None, description="The default branch's head; in the list only")
    job_count: int = Field(default=0, description='Deployed jobs; in the list only')
    last_run: ProjectLastRun | None = Field(default=None, description='The latest job run or run by hand; in the list only')
    branches: list[ProjectBranchOut]
    actions: list[str] | None = Field(default=None, description='What the caller may call on the project next (C18.2); a notebook is one of its files')
    git: list[ProjectBranchGitOut] = Field(default=[], description='With a new or removed remote: what it meant per branch')
    jobs: JobsDeployOut | None = Field(default=None, description='With a new default branch: what it deployed')


class PropertyOut(_Model):
    name: str
    logical_type: str | None
    physical_type: str | None
    required: bool
    description: str | None
    classification: str | None
    rules: list[RuleOut]


class QualityRunCreate(_Model):
    "One check of the contract to run again (data-quality-runs R2); none: every check."

    check: str | None = None


class QualityRuns(_Model):
    items: list[RunSummaryOut] = Field(description="The table's latest 20 runs, newest first")


class QualitySummary(_Model):
    contracts: int
    passing: int
    failing: int
    not_run: int


class QueryEngine(_Model):
    id: str
    available: bool
    state: str | None = None


class QueryEngines(_Model):
    "Not a ``*List``: the engines with the defaults that go with them, never paged."

    items: list[QueryEngine]
    default: str
    row_cap: int
    row_limits: list[int]


class QueryItemOut(_Model):
    id: str
    sql: str | None
    namespace: str | None
    status: str
    row_count: int
    elapsed_ms: int
    engine: str
    owner: str
    mine: bool
    started_at: datetime


class QueryOut(_Model):
    status: str
    columns: list[dict[str, str]]
    rows: list[list[Any]]
    row_count: int
    truncated: bool
    row_cap: int
    elapsed_ms: int
    error: str | None = None
    engine: str = Field(default='sqe')
    ran_as: str | None = None
    bytes_scanned: int | None = None


class QueryStatsOut(_Model):
    scope: Literal['me', 'workspace'] | str
    window: str
    total: int
    failed: int
    timeouts: int
    avg_ms: int
    max_ms: int
    rows: int
    people: int
    by_engine: dict[str, int]
    by_namespace: dict[str, int]
    items: list[QueryItemOut]


class ReasonOut(_Model):
    privilege: str
    granted: bool
    via: str | None
    group: str | None
    namespace: str | None
    table: str | None


class RecentOut(_Model):
    run_id: str
    run_at: datetime
    outcome: str


class RefreshRun(_Model):
    run_id: str
    number: int
    status: str
    run_as: str | None = Field(default=None, description="The job's identity (the owner), never the caller")
    identity_kind: str | None = None


class RefreshSource(_Model):
    table: str = Field(description='catalog.namespace.table')
    snapshot: str | None = Field(default=None, description='Its current snapshot id, as the viewer loads it')
    recorded: str | None = Field(default=None, description='Its snapshot id at the last successful refresh')
    stale: bool | None = Field(default=None, description='Changed since the last successful refresh; None when unknown')
    unknown: bool = Field(default=False, description='The viewer cannot load it')


class RefreshedStatus(_Model):
    id: str = Field(description='The refreshed table (for its refresh and delete)')
    last_refresh: LastRefresh | None = None
    last_success_at: datetime | None = None
    next_fire_at: datetime | None = None
    deployed: bool = Field(description="The job is deployed (the project's commit after the refreshed table was made)")
    job: str
    sources: list[RefreshSource] = Field(description='The sources the viewer can load; one it cannot is counted in unknown, never named')
    stale: bool = Field(description='A source the viewer can load changed since the last successful refresh')
    stale_sources: list[str]
    unknown: int = Field(description='Sources the viewer cannot load (counted, never named)')
    skipped: int = Field(description='Fires skipped because a refresh was still running')
    maintenance: Maintenance


class RefreshedTableIn(_Model):
    project: str = Field(description="The project's slug")
    model: str = Field(description="The dbt model's name or unique_id in the project's latest manifest")
    schedule: str | None = Field(default=None, description='A cron schedule (five fields); or interval_minutes')
    timezone: str = Field(default='UTC')
    interval_minutes: int | None = Field(default=None, description='1 to 5: refresh every few minutes, incremental models only (RT-6); or schedule')
    run_as: str = Field(default='owner', description="Only `owner`: a refreshed table's job runs as its owner")
    maintenance: bool = Field(default=True, description='Enrol the table in managed maintenance (data-table-maintenance-service TS-1): a `maintain-<table>` job in the same job file, daily (hourly with interval_minutes), as the owner; false switches it off for this table (recorded in the audit)')


class RefreshedTableInfo(_Model):
    id: str
    workspace: str
    project: str
    model: str
    model_id: str
    materialized: str
    table: str = Field(description='catalog.namespace.table, from the manifest')
    catalog: str
    namespace: str
    table_name: str
    job: str
    job_file: str
    schedule: str
    timezone: str
    interval_minutes: int | None = None
    sources: list[str]
    run_as: str = Field(default='owner')
    created_by: str
    created_at: datetime
    status: RefreshedStatus | None = Field(default=None, description='With status=true, and always on a single one')


class RefreshedTableList(_Model):
    items: list[RefreshedTableInfo]
    next_cursor: str | None = None


class RemoteBranch(_Model):
    name: str


class RemoteBranches(_Model):
    items: list[RemoteBranch]


class RemovedOut(_Model):
    removed: int
    policies: list[dict[str, Any]]


class ResultManifest(_Model):
    columns: list[ColumnSchema]
    row_count: int
    page_count: int
    byte_count: int
    truncated: bool


class ResultPage(_Model):
    row_offset: int
    row_count: int
    rows: list[list[Any]]
    next_cursor: str | None = None


class RowFilterOut(_Model):
    expression: str
    groups: list[str]
    except_groups: list[str]
    applies_to_me: bool
    source: Literal['portal', 'unity'] | str = Field(default='portal')


class RuleOut(_Model):
    key: str
    name: str | None
    column: str | None
    kind: str
    metric: str | None
    operator: str | None
    expected: str | None
    unit: str | None
    dimension: str | None
    severity: str | None
    checked: bool


class RunAsGrantOut(_Model):
    "One active run-as grant (``/account/v1/run-as-grants``). ``jobs`` is set for the grant of this service's jobs\nclient: the person's deployed owner jobs, which all run on it. CIDP does not say which job a grant serves, and this\nservice keeps no grant id, so the link is per client, not per grant. ``null``: another client's grant."

    grant_id: str
    client_id: str
    scopes: list[str]
    audiences: list[str]
    created_at: datetime
    expires_at: datetime
    last_used_at: datetime | None = None
    jobs: list[GrantJobOut] | None = None


class RunCatalogScope(_Model):
    "data-run-catalog-scope D5: ``sent`` when runs get a run token and a catalog scope for SQE. It says the scope is\nsent, never that it is enforced: enforcement is SQE's, where its ``[session.catalog_scope]`` is set."

    state: Literal['off', 'sent'] | str


class RunCatalogScopeInfo(_Model):
    "The catalog scope sent to SQE with the run's token (data-run-catalog-scope D3). Sent, not enforced: SQE\nenforces it where its ``[session.catalog_scope]`` is set (config ``run_catalog_scope.state``)."

    mode: Literal['bindings', 'narrow', 'listed', 'grants'] | str
    catalogs: dict[str, Literal['read_write', 'read_only'] | str]
    set_by: str | None = Field(default=None, description='A widened scope: who set it (a person reference)')


class RunNow(_Model):
    job_parameters: dict[str, str] | None = None
    idempotency_token: str | None = Field(default=None, description="Databricks' name for the Idempotency-Key header; the same value in both, or one of them")


class RunOut(_Model):
    id: str
    namespace: str
    table: str
    status: str
    total: int
    passed: int
    failed: int
    errored: int
    score: float | None
    contract_version: int | None
    contract_changed: bool
    snapshot_id: int | None
    started_at: datetime
    started_by: str
    elapsed_ms: int
    scope: str = Field(default='full')
    source: Literal['contract', 'dbt'] | str = Field(default='contract')
    warned: int = Field(default=0)
    job_run_id: str | None = None
    checks: list[CheckOut]
    table_state: Literal['published', 'unchanged', 'refused', 'skipped'] | str | None = None


class RunScopeCapIn(_Model):
    cap: Literal['bindings', 'listed', 'grants'] | str


class RunScopeCapOut(_Model):
    workspace: str
    cap: Literal['bindings', 'listed', 'grants'] | str


class RunSummaryOut(_Model):
    id: str
    namespace: str
    table: str
    status: str
    total: int
    passed: int
    failed: int
    errored: int
    score: float | None
    contract_version: int | None
    contract_changed: bool
    snapshot_id: int | None
    started_at: datetime
    started_by: str
    elapsed_ms: int
    scope: str = Field(default='full')
    source: Literal['contract', 'dbt'] | str = Field(default='contract')
    warned: int = Field(default=0)
    job_run_id: str | None = None


class SampleColumn(_Model):
    name: str
    type: str
    classification: str


class SampleInfo(_Model):
    columns: list[SampleColumn]
    rows: list[list[Any]]
    truncated: bool


class SampleQuestion(_Model):
    question: str
    expected: dict[str, Any] | None = Field(default=None, description='What an evaluation checks in the answer. Only the owner sees and sets it; left out on an update, the question keeps the one it has')


class SavedChartIn(_Model):
    name: str
    spec: ChartSpec


class SavedChartList(_Model):
    items: list[SavedChartOut]
    next_cursor: str | None = None


class SavedChartOut(_Model):
    id: str
    name: str
    position: int
    spec: ChartSpec
    created_at: datetime
    updated_at: datetime


class SavedChartUpdate(_Model):
    "A partial update: only the fields sent change. The query's version comes in ``If-Match``."

    name: str | None = None
    spec: ChartSpec | None = None
    position: int | None = None


class SavedQueryIn(_Model):
    name: str
    description: str = Field(default='')
    sql: str
    shared: bool = Field(default=False)
    folder: str = Field(default='')
    parameters: list[Definition] | None = None
    compute_profile: str | None = None


class SavedQueryList(_Model):
    items: list[SavedQueryOut]
    next_cursor: str | None = None


class SavedQueryOut(_Model):
    id: str
    name: str
    description: str
    sql: str
    shared: bool
    folder: str
    owner: str
    mine: bool
    version: int
    created_at: datetime
    updated_at: datetime
    parameters: list[Definition] | None = None
    compute_profile: str | None = None
    actions: list[str] | None = Field(default=None, description='What the caller may call on the query next (C18.2); when one query is read')


class SavedQueryUpdate(_Model):
    "A partial update: only the fields sent change. The version edited comes in ``If-Match``."

    name: str | None = None
    description: str | None = None
    sql: str | None = None
    shared: bool | None = None
    folder: str | None = None
    parameters: list[Definition] | None = None
    compute_profile: str | None = None


class Schedule(_Model):
    cron: str
    timezone: str = Field(default='UTC')
    paused: bool = Field(default=False)


class SchemaCreate(_Model):
    name: str
    location_name: str | None = None


class SchemaInfo(_Model):
    name: str
    catalog_name: str
    full_name: str
    location_name: str | None = None
    storage_root: str | None = None


class SchemaList(_Model):
    items: list[SchemaInfo]
    next_cursor: str | None = None


class SearchGroup(_Model):
    kind: Literal['table', 'column', 'term', 'project', 'file'] | str
    hits: list[SearchHit]
    more: bool


class SearchHit(_Model):
    kind: Literal['table', 'column', 'term', 'project', 'file'] | str
    workspace: str
    title: str
    match: Literal['name', 'synonym', 'description', 'path', 'content'] | str
    catalog: str | None = None
    namespace: str | None = None
    table: str | None = None
    column: str | None = None
    type: str | None = None
    term: str | None = None
    status: str | None = None
    project: str | None = None
    branch: str | None = None
    snippet: str | None = None
    owner: str | None = None
    updated_at: datetime | None = None


class SearchOut(_Model):
    terms: list[SearchTerm]
    tables: list[SearchTable]
    truncated: bool


class SearchResults(_Model):
    groups: list[SearchGroup]
    truncated: bool


class SearchTable(_Model):
    catalog: str
    namespace: str
    table: str
    match: str
    term: str | None = None


class SearchTerm(_Model):
    id: str
    name: str
    synonyms: list[str]
    status: str


class SecretExplainOut(_Model):
    allowed: bool
    need: str
    via: str | None
    group: str | None
    privilege: str | None
    missing: str | None
    summary: str


class SecretGrantIn(_Model):
    group: str
    privilege: str


class SecretGrantOut(_Model):
    group: str
    privilege: str
    granted_by: str
    granted_at: datetime
    source: str


class SecretOut(_Model):
    key: str
    version: int
    kind: str
    meta: dict[str, Any]
    updated_at: datetime
    updated_by: str
    last_used_at: datetime | None
    used_by: list[SecretUseOut] | None = None


class SecretPermissionsOut(_Model):
    owner_group: str | None
    grants: list[SecretGrantOut]


class SecretPermissionsUpdate(_Model):
    "Every grant of the scope (groups only) and, optionally, a new owner group."

    grants: list[SecretGrantIn] | None = None
    owner_group: str | None = None


class SecretRewrapOut(_Model):
    rewrapped: int
    remaining: dict[str, int]


class SecretScopeCreate(_Model):
    "A scope's name (unique in the workspace) and its owner group (one of the workspace's groups; default: its\nadmin group)."

    name: str
    owner_group: str | None = None


class SecretScopeOut(_Model):
    id: str
    name: str
    kind: str
    owner_group: str | None
    privileges: list[str]
    secrets: int
    created_at: datetime
    created_by: str
    source: str


class SecretScopes(_Model):
    items: list[SecretScopeOut]


class SecretUseOut(_Model):
    "A project file that read the secret, from a run or a notebook, and the job when it ran in one; never who."

    project: str
    path: str
    kind: str
    job: str | None
    used_at: datetime
    uses: int


class SecretValue(_Model):
    "The secret's value; it is encrypted at rest and never answered."

    value: str


class Secrets(_Model):
    items: list[SecretOut]


class SelectAdminMissing(_Model):
    role: str
    catalog: str
    tables: list[str]


class SelectBackfillOut(_Model):
    applied: list[str]
    coverage: SelectCoverageOut


class SelectCatalog(_Model):
    catalog: str
    tables: int
    missing: list[SelectMissing]
    outside: Literal['samples', 'system'] | str | None = None
    listed: bool
    note: str | None = None


class SelectCoverageOut(_Model):
    checked_at: str
    ranger_select: bool
    complete: bool
    catalogs: list[SelectCatalog]
    platform_admin_roles: list[SelectAdminMissing]


class SelectMissing(_Model):
    namespace: str
    table: str
    principals: list[str]


class SessionPackages(_Model):
    kernel_id: str
    notebook: str = Field(description="The path of the kernel's notebook")
    packages: list[str] = Field(description='What was asked for with `%pip install`; gone when the kernel restarts')


class SessionPip(_Model):
    "Whether ``%pip install`` works in this workspace's kernels."

    enabled: bool


class ShortSecretOut(_Model):
    scope_kind: str
    workspace: str
    scope: str
    owner_ref: str | None = None
    key: str


class ShortSecrets(_Model):
    items: list[ShortSecretOut]


class SlaOut(_Model):
    "An ODCS ``slaProperties`` entry; ``checked`` when a run evaluates it (a freshness SLA, data-contracts-gap D4)."

    key: str | None
    property: str
    value: Any | None = None
    unit: str | None = None
    element: str | None = None
    checked: bool


class SnapshotInfo(_Model):
    snapshot_id: int
    parent_snapshot_id: int | None
    timestamp_ms: int | None
    operation: str | None
    added_records: int | None
    deleted_records: int | None
    added_files: int | None
    deleted_files: int | None
    total_records: int | None
    current: bool
    time_travel_sql: str | None = None


class SnapshotList(_Model):
    items: list[SnapshotInfo]
    next_cursor: str | None = None


class SourceQualityOut(_Model):
    "The latest quality run of one source on a table (data-dbt-lineage-quality DL-7, design D4)."

    source: Literal['contract', 'dbt'] | str
    status: Literal['passed', 'warning', 'failed', 'error'] | str
    score: float | None
    checked_at: datetime
    run_id: str


class SpaceColumn(_Model):
    name: str
    type: str
    doc: str | None
    classification: str
    stats: ColumnStatsOut | None = Field(default=None, description="Counts from the caller's own latest profile; never a value")


class SpaceImport(_Model):
    "A space of another product, such as a Databricks Genie space. A field the import does not know is not an error:\nits name comes back under ``not_carried``."

    name: str
    description: str = Field(default='')
    tables: list[str] | None = Field(default=None, description='Tables by full name, catalog.namespace.table, in order')
    instructions: str = Field(default='')
    sample_questions: list[str] | None = None
    sql: list[ImportSql] | None = Field(default=None, description='Example and trusted SQL')


class SpaceImported(_Model):
    space: SpaceOut
    saved_query_ids: list[str] = Field(description='The private saved queries made of sql, in its order')
    unreadable_tables: list[str] = Field(description='Tables of the import the caller cannot read, or that do not exist')
    not_carried: list[str] = Field(description='Names of the fields the import does not know, at most fifty')


class SpaceIn(_Model):
    name: str
    description: str = Field(default='')
    instructions: str = Field(default='', description='What the agent must know; everyone who sees the space reads it')
    shared: bool = Field(default=False)
    tables: list[str] | None = Field(default=None, description='Tables by full name, catalog.namespace.table, in order')
    glossary_terms: list[str] | None = Field(default=None, description='Glossary terms of the workspace, in order')
    sample_questions: list[SampleQuestion] | None = Field(default=None, description='Questions the space should answer, in order')
    trusted_queries: list[str] | None = Field(default=None, description='Saved queries whose answers the owner trusts, in order')


class SpaceList(_Model):
    items: list[SpaceSummary]
    next_cursor: str | None = None


class SpaceOut(_Model):
    "A space with everything of it the caller may see; the rest is only counted."

    id: str
    name: str
    description: str
    shared: bool
    owner: str
    mine: bool
    version: int
    created_at: datetime
    updated_at: datetime
    instructions: str
    tables: list[SpaceTable]
    hidden_tables: int = Field(description='Tables the caller cannot read, or that are gone')
    glossary_terms: list[SpaceTerm]
    hidden_terms: int = Field(description='Terms the caller cannot see, or that are gone')
    sample_questions: list[SampleQuestion]
    trusted_queries: list[TrustedQuery]
    hidden_queries: int = Field(description='Trusted queries the caller cannot see, that are gone, or that read a table hidden here')
    actions: list[str] | None = Field(default=None, description='What the caller may call on the space next (C18.2)')


class SpaceSummary(_Model):
    "A space without its contents, as the list shows it."

    id: str
    name: str
    description: str
    shared: bool
    owner: str
    mine: bool
    version: int
    created_at: datetime
    updated_at: datetime


class SpaceTable(_Model):
    "A table as the caller reads it."

    catalog: str
    namespace: str
    table: str
    comment: str | None
    classification: str
    column_count: int
    columns: list[SpaceColumn] = Field(description='The first columns; fewer than column_count when the space is large')


class SpaceTerm(_Model):
    id: str
    name: str
    definition: str
    synonyms: list[str]
    filter_expression: str | None


class SpaceUpdate(_Model):
    "A partial update: only the fields sent change, and a list sent replaces the stored one. The version edited\ncomes in ``If-Match``."

    name: str | None = None
    description: str | None = None
    instructions: str | None = None
    shared: bool | None = None
    tables: list[str] | None = None
    glossary_terms: list[str] | None = None
    sample_questions: list[SampleQuestion] | None = None
    trusted_queries: list[str] | None = None
    remove_hidden: bool = Field(default=False, description='Also drop what the caller cannot see from the lists sent; otherwise a hidden item stays, at the end')


class SparkOut(_Model):
    state: str
    kernels: int
    runs: int


class SqeOut(_Model):
    status: str
    version: str | None = None
    uptime_seconds: int | None = None
    workers: int | None = None
    healthy_workers: int | None = None


class SqlAlertEvaluationList(_Model):
    items: list[SqlAlertEvaluationOut]
    next_cursor: str | None = None


class SqlAlertEvaluationOut(_Model):
    "One evaluation. It never holds the value."

    id: str
    evaluated_at: datetime
    state: Literal['ok', 'triggered', 'error', 'unknown'] | str
    outcome_code: str | None = None
    query_version: int | None = None
    duration_ms: int
    value_withheld: str | None = None


class SqlAlertIn(_Model):
    name: str
    saved_query_id: str = Field(description="Your own saved query or a shared one; its parameters' defaults apply")
    column: str = Field(description='The result column it looks at')
    reducer: Literal['first', 'min', 'max', 'count', 'sum', 'avg'] | str = Field(default='first', description="How the column's rows become one value")
    op: Literal['>', '>=', '<', '<=', '=', '!=', 'is_null'] | str
    threshold: bool | int | float | str | None = Field(default=None, description='What the value is compared with; none with is_null')
    schedule: Schedule
    destinations: list[str | EmailTarget] | None = Field(default=None, description="Names of the workspace's notification destinations, 'owner', or {email}")
    renotify: Literal['once', 'each', 'interval'] | str = Field(default='once', description='While it stays triggered: once, at each evaluation, or every renotify_minutes')
    renotify_minutes: int | None = None
    include_value: bool = Field(default=False, description='Put the value in the message; it is withheld when a source is masked, filtered, tagged, personal or unknown')


class SqlAlertList(_Model):
    items: list[SqlAlertOut]
    next_cursor: str | None = None


class SqlAlertOut(_Model):
    id: str
    workspace: str
    name: str
    saved_query_id: str
    saved_query_name: str
    owner: str
    mine: bool
    column: str
    reducer: Literal['first', 'min', 'max', 'count', 'sum', 'avg'] | str
    op: Literal['>', '>=', '<', '<=', '=', '!=', 'is_null'] | str
    threshold: bool | int | float | str | None = None
    schedule: Schedule
    destinations: list[str | EmailTarget] = Field(description='Email addresses show to the owner only')
    renotify: Literal['once', 'each', 'interval'] | str
    renotify_minutes: int | None = None
    include_value: bool
    state: Literal['ok', 'triggered', 'error', 'unknown'] | str
    state_changed_at: datetime
    outcome_code: str | None = Field(default=None, description='Why the last evaluation did not decide')
    value_withheld: str | None = Field(default=None, description='protected_source: the last value may not be sent')
    last_evaluated_at: datetime | None = None
    next_evaluation_at: datetime | None = Field(default=None, description='None while it is paused')
    version: int
    created_at: datetime
    updated_at: datetime
    actions: list[str] | None = None


class SqlAlertUpdate(_Model):
    "Only the fields to change. An operator who is not the owner sends ``paused: true`` and nothing else."

    name: str | None = None
    column: str | None = None
    reducer: Literal['first', 'min', 'max', 'count', 'sum', 'avg'] | str | None = None
    op: Literal['>', '>=', '<', '<=', '=', '!=', 'is_null'] | str | None = None
    threshold: bool | int | float | str | None = None
    schedule: Schedule | None = None
    destinations: list[str | EmailTarget] | None = None
    renotify: Literal['once', 'each', 'interval'] | str | None = None
    renotify_minutes: int | None = None
    include_value: bool | None = None
    paused: bool | None = Field(default=None, description='Pause or resume without sending the schedule')


class SqlEndpoint(_Model):
    "A SQL endpoint the deployment publishes (data-api-consistency C21): SQE's own protocol, never proxied."

    protocol: Literal['trino', 'flight_sql'] | str
    url: str
    tls: bool
    auth: SqlEndpointAuth


class SqlEndpointAuth(_Model):
    "How a SQL client signs in (C21): the person's own token from the realm, through the CLI's public client.\n``device_code`` for scripts, ``authorization_code`` (PKCE) for Trino's external authentication. Never a token."

    type: Literal['oauth2'] | str = Field(default='oauth2')
    issuer: str
    client_id: str
    flows: list[Literal['device_code', 'authorization_code'] | str]


class StatementColumn(_Model):
    name: str
    type: str


class StatementExecute(_Model):
    "A statement to run now. The rows come back in the answer and nothing of them is kept; a long run or a result\nto page through is a submitted statement (``statements_submit``)."

    sql: str
    engine: Literal['sqe', 'spark'] | str = Field(default='sqe')
    catalog: str | None = None
    schema_: str | None = Field(default=None, alias='schema')
    parameters: list[Given] | None = None
    compute_profile: str | None = None
    row_limit: int | None = None


class StatementExplain(_Model):
    sql: str
    engine: Literal['sqe', 'spark'] | str = Field(default='sqe')
    catalog: str | None = None
    schema_: str | None = Field(default=None, alias='schema')
    parameters: list[Given] | None = None
    compute_profile: str | None = None


class StatementFailure(_Model):
    "Why a statement failed: the code the synchronous route answers a 403 or 422 with (a refusal:\n``policy_conflict``, ``privilege_refused``, ``service_account``, ``catalog_*``; the engine failed it:\n``statement_failed``, its message the engine's), ``failed`` (a failure with no code of its own), ``timeout``,\n``token_expired``, ``unauthenticated``, ``unavailable`` (the engine could not be reached), ``too_many_requests``\n(the engine was busy; submit it again in a few seconds), ``compute_profile_*`` (the profile is unknown, not\nbound, full or still starting), ``replica_lost``, ``outcome_unknown`` or ``internal``.\n\n``outcome_unknown`` (sql 1.7): a write was sent and its answer was lost, it ran out of time, or the service stopped\nwhile it ran. It may or may not have changed the table: check the table before you run it again, never retry it\nblindly. ``cause`` says why. ``timeout`` and ``replica_lost`` are then a read's only."

    code: str
    message: str
    cause: Literal['lost_answer', 'timeout', 'replica_lost'] | str | None = Field(default=None, description='Why the outcome is unknown; only with code outcome_unknown (sql 1.7), left out otherwise.')


class StatementInfo(_Model):
    id: str
    state: Literal['PENDING', 'RUNNING', 'SUCCEEDED', 'FAILED', 'CANCELED', 'CLOSED'] | str
    engine: str
    catalog: str
    schema_: str | None = Field(default=None, alias='schema')
    query_tag: str | None = None
    submitted_at: datetime
    finished_at: datetime | None = None
    expires_at: datetime | None = None
    error: StatementFailure | None = None
    manifest: ResultManifest | None = None
    result: ResultPage | None = None


class StatementSubmit(_Model):
    sql: str
    engine: Literal['sqe', 'spark'] | str = Field(default='sqe')
    catalog: str | None = None
    schema_: str | None = Field(default=None, alias='schema')
    wait_timeout: int = Field(default=10)
    on_wait_timeout: Literal['CONTINUE', 'CANCEL'] | str = Field(default='CONTINUE')
    row_limit: int | None = None
    query_tag: str | None = None
    compute_profile: str | None = None


class StatementTranspile(_Model):
    sql: str
    dialect: Literal['sqe', 'databricks', 'spark', 'trino', 'athena', 'snowflake', 'bigquery', 'redshift', 'postgres'] | str = Field(default='databricks')
    engine: Literal['sqe', 'spark'] | str | None = None
    schema_: str | None = Field(default=None, alias='schema')


class StorageLocationGrant(_Model):
    group: str
    privilege: str = Field(description='CREATE EXTERNAL VOLUME')


class StorageLocationGrantInfo(_Model):
    group: str
    privilege: str
    granted_by: str
    granted_at: datetime


class StorageLocationIn(_Model):
    name: str
    url: str
    comment: str | None = None


class StorageLocationInfo(_Model):
    name: str
    url: str
    comment: str | None = None
    catalogs: int = Field(default=0)
    schemas: int = Field(default=0)


class StorageLocationList(_Model):
    items: list[StorageLocationInfo]
    next_cursor: str | None = None


class StorageLocationPatch(_Model):
    comment: str | None = None


class StorageLocationPermissions(_Model):
    grants: list[StorageLocationGrantInfo]


class StorageLocationPermissionsUpdate(_Model):
    grants: list[StorageLocationGrant] | None = None


class StorageNotificationsOut(_Model):
    "Counts only (data-file-arrival FA1): nothing about a record is echoed."

    received: int
    accepted: int
    duplicates: int
    skipped: int
    unmatched: int


class StrayOut(_Model):
    id: int
    name: str
    catalog: str
    resource: str


class StraysOut(_Model):
    policies: list[StrayOut]


class StraysRemove(_Model):
    "The ids of the stray policies to delete (the ones still stray are deleted, the rest left alone)."

    ids: list[int]


class SubjectEraseOut(_Model):
    subject_ref: str
    audit_events_pseudonymised: int
    erased: dict[str, int]


class SubjectExportOut(_Model):
    subject_ref: str
    audit_events: list[dict[str, Any]]
    data: dict[str, list[dict[str, Any]]]


class SuggestionOut(_Model):
    id: str
    column: str | None
    kind: str
    rule: dict[str, Any]
    reason: str


class SuggestionSourceOut(_Model):
    workspace: str | None
    namespace: str
    table: str
    column: str
    classification: str
    transformation: str


class SuggestionsApply(_Model):
    "The suggestions to merge, by id; the server computes them again, the client never sends rules."

    ids: list[str]
    version: int


class SuggestionsOut(_Model):
    snapshot_id: int | None
    current_snapshot_id: int | None
    stale: bool
    scope: str
    profiled_at: datetime
    suggestions: list[SuggestionOut]


class SystemComputeProfileOut(_Model):
    "A compute profile the workspace may use (data-compute-profiles CP3-1): its state, never its address."

    name: str
    label: str
    size: str
    state: str
    default: bool


class SystemJobRunOut(_Model):
    id: str
    project: str
    job: str
    number: int
    status: str
    trigger: str
    identity: str
    created_at: datetime
    started_at: datetime | None
    can_cancel: bool


class SystemKernelOut(_Model):
    id: str
    project: str
    project_name: str
    path: str
    branch: str | None
    job: bool
    owner: str
    mine: bool
    status: str
    running: bool
    engine: str
    created_at: datetime
    last_used_at: datetime
    can_stop: bool
    memory_bytes: int | None = None
    memory_limit_bytes: int | None = None


class SystemOut(_Model):
    operator: bool
    executor: bool
    limits: LimitsOut
    kernels: list[SystemKernelOut]
    runs: list[SystemRunOut]
    job_runs: list[SystemJobRunOut]
    jobs: JobsSummaryOut
    spark: SparkOut
    sqe: SqeOut
    statements: int = Field(default=0)
    compute_profiles: list[SystemComputeProfileOut] = Field(default=[])


class SystemRunOut(_Model):
    id: str
    project: str
    project_name: str
    action: str
    path: str
    branch: str
    status: str
    engine: str
    started_by: str
    mine: bool
    created_at: datetime
    started_at: datetime | None
    can_cancel: bool


class SystemTagOut(_Model):
    "A tag the portal computes from the object and nobody sets (data-tag-inheritance TI-5): ``class=<level>``, the\nclassification of a table or view (``column`` null) and of each of its columns. Read only: changed by\nclassifying, refused by tagging (422 ``system_tag``)."

    column: str | None = None
    tag: str
    value: str
    source: Literal['column', 'table', 'default'] | str = Field(description="Where the level comes from: the column's own classification, the table's, or the default")
    read_only: bool = Field(default=True)


class TableAbout(_Model):
    created_at: datetime | None = Field(default=None, description="None when the table's metadata no longer says")
    written_by: TableWriter | None = Field(default=None, description='The latest job lineage saw write the table from other tables; never a person')


class TableAccess(_Model):
    owner: str | None
    owner_kind: Literal['group', 'user'] | str | None = None
    readable_groups: int = Field(description='Groups whose own or inherited grants let them read the table')
    masked_columns: int = Field(description='Columns with a mask, for anyone')
    masked_for_me: int = Field(description='Columns masked for you')
    row_filter: bool
    row_filter_for_me: bool


class TableContracts(_Model):
    items: list[ContractListItem] = Field(description="The catalog's contracts on tables the caller can read")


class TableInfo(_Model):
    name: str
    catalog_name: str
    schema_name: str
    full_name: str
    table_type: str = Field(default='ICEBERG')
    storage_location: str | None
    format_version: int | None
    columns: list[ColumnInfo]
    partition_fields: list[str]
    current_snapshot_id: int | None
    current_snapshot: SnapshotInfo | None = None
    classification: str
    classification_explicit: bool = Field(default=False)
    contract: ContractStatusOut | None = Field(default=None, description='With expand=contract; None: no contract')
    profile: ProfileSummaryOut | None = Field(default=None, description='With expand=profile: your latest profile')
    refreshed: RefreshedStatus | None = Field(default=None, description='With expand=refreshed: its freshness when a refreshed table keeps it (data-refreshed-tables)')
    expand_errors: list[str] | None = Field(default=None, description='Expanded parts that could not be read now')
    actions: list[str] | None = Field(default=None, description='What the caller may call on the table next (C18.2)')


class TableLineageCounts(_Model):
    upstream: int = Field(description='Tables and views it reads from directly, those hidden from you included')
    downstream: int = Field(description='Tables and views that read from it directly, those hidden from you included')


class TableList(_Model):
    items: list[TableSummary]
    next_cursor: str | None = None


class TableOverview(_Model):
    "``lineage`` and ``access`` are None when they could not be read; ``errors`` names them."

    name: str
    catalog_name: str
    schema_name: str
    full_name: str
    about: TableAbout
    lineage: TableLineageCounts | None = None
    access: TableAccess | None = None
    errors: list[Literal['lineage', 'access'] | str] | None = None


class TableSummary(_Model):
    name: str
    catalog_name: str
    schema_name: str
    full_name: str


class TableTermOut(_Model):
    id: str
    name: str
    definition: str
    column: str
    status: str


class TableTerms(_Model):
    items: list[TableTermOut]


class TableWriter(_Model):
    producer: str = Field(description='The lineage producer that reported the write, such as sqe or spark')
    job_kind: str = Field(description='What wrote it: ctas, insert, merge, dbt, …')
    written_at: datetime


class TagOnColumnOut(_Model):
    "A governed tag on a column (data-tag-access TA-5): its mask and row filter and whether they apply to me."

    column: str
    tag: str = Field(description="The catalog's tag by its bare name (`pii`); another catalog's tag as `<catalog>.<name>`")
    mask_type: str | None
    mask_applies_to_me: bool
    row_filter: str | None
    filter_applies_to_me: bool
    source: Literal['column', 'table', 'schema'] | str = Field(default='column', description='Where the tag sits: on the column itself, or on its table (`sqe.table-tags`) or its schema (`sqe.schema-tags`, while SQE inherits schema tags), whose tags count on every top-level column')


class TagOut(_Model):
    "A governed tag of the catalog, by its bare name: the catalog it belongs to is the route's (data-tag-access\nTA-13). Ranger names it ``<catalog>.<name>``, and so does the service in ``sqe.column-tags`` (task 6.7)."

    name: str
    description: str
    mask_type: str | None
    mask_except: list[str]
    row_filter: str | None
    filter_groups: list[str]
    filter_except: list[str]
    allowed_values: list[str] | None = None
    set_by: str
    set_at: datetime


class TagsOut(_Model):
    items: list[TagOut]
    policies: bool
    can_manage: bool


class TemplateOut(_Model):
    id: str
    kind: str
    type: str
    version: int
    label: str
    description: str
    source: str
    builtin: bool
    pending: str | None
    open: str | None
    extension: str | None
    files: list[str]


class TemplateRepoChange(_Model):
    "What changes; a missing field keeps the stored one."

    url: str | None = None
    ref: str | None = None
    commit: str | None = None
    enabled: bool | None = None


class TemplateRepoCreate(_Model):
    "A repository of project templates: its slug, URL, ref and (optionally) the commit to pin."

    slug: str
    url: str
    ref: str = Field(default='main')
    commit: str | None = None
    enabled: bool = Field(default=True)


class TemplateRepoOut(_Model):
    id: str
    slug: str
    url: str
    ref: str
    commit: str
    enabled: bool
    templates: list[str]
    files: int
    size: int
    synced_at: datetime
    synced_by: str
    created_at: datetime


class TemplateRepos(_Model):
    items: list[TemplateRepoOut]


class TemplateTypeOut(_Model):
    id: str
    pending: str | None


class TemplatesOut(_Model):
    types: list[TemplateTypeOut]
    projects: list[TemplateOut]
    starters: list[TemplateOut]


class TermOut(_Model):
    id: str
    name: str
    definition: str
    synonyms: list[str]
    filter_expression: str | None
    owner_group: str
    status: str
    version: int
    updated_at: datetime
    updated_by: str
    columns: list[LinkOut]
    hidden_links: int
    warnings: list[str]
    actions: list[str] | None = Field(default=None, description='What the caller may call on the term (C18.2): update, update-status, delete; null in a list')


class TermVersionOut(_Model):
    version: int
    change: str
    changed_at: datetime
    changed_by: str
    snapshot: dict[str, Any]


class TestOut(_Model):
    ok: bool
    code: str | None = None
    message: str | None = None


class TranspileOut(_Model):
    dialect: str
    target: str = Field(default='sqe')
    statements: list[TranspiledStatement]
    translated: int
    needs_review: int
    blocked: int


class TranspileReason(_Model):
    code: str
    message: str


class TranspiledStatement(_Model):
    index: int
    line: int
    status: Literal['translated', 'needs_review', 'blocked'] | str
    sql: str | None = None
    reasons: list[TranspileReason] = Field(default=[])
    notes: list[TranspileReason] = Field(default=[])
    check: Literal['explained', 'failed', 'not_checked', 'skipped'] | str


class TrustedQuery(_Model):
    "A saved query whose answer the space's owner trusts; run it with ``spaces_run_trusted``."

    id: str
    name: str
    description: str
    sql: str
    parameters: list[Definition] | None = None
    shared: bool


class TrustedResult(_Model):
    "The rows of a trusted query, as the caller sees them, and the query as it ran."

    state: Literal['SUCCEEDED'] | str = Field(default='SUCCEEDED')
    columns: list[StatementColumn]
    rows: list[list[Any]]
    row_count: int
    truncated: bool
    row_cap: int
    elapsed_ms: int
    engine: str
    ran_as: str | None = None
    bytes_scanned: int | None = None
    trusted: Literal[True] | str = Field(default=True)
    query: TrustedQuery
    query_version: int


class TrustedRun(_Model):
    values: dict[str, str | int | bool | list[str] | None] | None = Field(default=None, description="Values by parameter name; one left out takes the query's default")


class Unmapped(_Model):
    widget_id: str
    title: str
    kind: str
    reason: Literal['unknown_kind', 'chart_not_drawable', 'too_many_charts'] | str


class Upload(_Model):
    upload_id: str
    scope: Literal['personal', 'workspace'] | str = Field(description="personal: the uploader's alone; workspace: anyone who may see the workspace")
    mine: bool = Field(description='The caller uploaded it (who else did is not said)')
    format: Literal['parquet', 'csv', 'json'] | str
    options: dict[str, Any]
    size_bytes: int
    state: Literal['RECEIVING', 'STAGED', 'LOADING', 'LOADED', 'FAILED', 'REJECTED', 'EXPIRED'] | str
    scanner: str
    catalog: str = Field(description='The catalog the file is loaded into (the home catalog until a load names another)')
    schema_name: str | None = None
    table_name: str | None = None
    mode: Literal['create', 'append'] | str | None = None
    row_count: int | None = None
    error_code: str | None = None
    created_at: datetime


class UploadFromProject(_Model):
    project: str = Field(description="The project's id (slug)")
    branch: str = Field(description='The branch holding the file')
    path: str = Field(description="The file's path in the project, `/`-separated")
    format: Literal['parquet', 'csv', 'json'] | str
    delimiter: str = Field(default=',')
    header: bool = Field(default=True)


class UploadFromVolume(_Model):
    catalog: str = Field(description="The volume's catalog, one of the workspace's")
    schema_: str = Field(alias='schema')
    volume: str
    path: str = Field(description="The file, relative to the volume's root")
    format: Literal['parquet', 'csv', 'json'] | str
    delimiter: str = Field(default=',')
    header: bool = Field(default=True)


class UploadLoad(_Model):
    catalog: str | None = Field(default=None, description="One of the workspace's catalogs, bound read-write (403 catalog_read_only otherwise); none: the home catalog")
    schema_: str = Field(alias='schema', description='A schema of that catalog')
    table: str
    mode: Literal['create', 'append'] | str = Field(default='create')
    confirm: bool = Field(default=False, description='Load a file already loaded into this table again (I7)')


class Uploads(_Model):
    items: list[Upload]


class UpstreamProblemOut(_Model):
    workspace: str | None
    namespace: str
    table: str
    depth: int
    reason: Literal['failing', 'changed'] | str
    status: str
    last_run_at: datetime
    last_written_at: datetime | None
    source: Literal['contract', 'dbt'] | str = Field(default='contract')
    sources: list[SourceQualityOut] = Field(default=[])


class UpstreamProblemsOut(_Model):
    items: list[UpstreamProblemOut]
    hidden: int
    truncated: bool


class VerificationOut(_Model):
    "When the chain was last walked (data-audit-last-verified V2): the detection run and an admin's check."

    scheduled: VerificationRun | None
    manual: VerificationRun | None
    interval_hours: float
    manual_started_at: datetime | None = None


class VerificationRun(_Model):
    checked_at: datetime
    ok: bool | None
    checked: int | None
    first_broken_seq: int | None = None
    reason: str | None = None
    export_matches: bool | None = None


class VerifyOut(_Model):
    ok: bool
    checked: int
    first_broken_seq: int | None
    reason: str | None
    purged_through_seq: int | None
    verified_at: datetime | None = None
    export: ExportCheck | None = None


class VerifyStartedOut(_Model):
    "The check takes longer than one request may (data-audit-verify-background): it goes on, and its result is the\n``manual`` check of ``GET /audit/chain`` once that is newer than ``started_at``."

    started_at: datetime


class ViewInfo(_Model):
    name: str
    catalog_name: str
    schema_name: str
    full_name: str
    columns: list[ColumnInfo]
    view_definition: str | None
    default_schema: str | None = None
    version_id: int | None
    versions: int = Field(default=1)
    classification: str
    classification_explicit: bool = Field(default=False)
    reads: list[str] | None = Field(default=None, description='Tables and views the definition reads, as you see it')
    reads_known: bool = Field(default=False)
    representations: list[ViewRepresentation] | None = Field(default=None, description='The SQL text of each dialect the current version holds, in the order the catalog stores them; view_definition is the sqe text, else trino, else spark')
    readable_by: list[str] | None = Field(default=None, description='The engines that can read the view: sqe (a sqe, trino or spark text) and spark (a spark text)')


class ViewList(_Model):
    items: list[TableSummary]
    next_cursor: str | None = None


class ViewRepresentation(_Model):
    dialect: str = Field(description="The SQL dialect the text is written in: sqe, trino or spark ('' when not said)")
    sql: str


class VolumeCreate(_Model):
    name: str
    comment: str | None = None
    owner_group: str | None = Field(default=None, description="None: the workspace's admin group")
    volume_type: Literal['MANAGED', 'EXTERNAL'] | str = Field(default='MANAGED', description='EXTERNAL: over storage_path below storage_location; data.admin only (FA5)')
    storage_location: str | None = Field(default=None, description='EXTERNAL: a registered storage location')
    storage_path: str | None = Field(default=None, description='EXTERNAL: the prefix below the location')


class VolumeCredentialsRequest(_Model):
    path: str = Field(description='A single managed volume file: /Volumes/<catalog>/<schema>/<volume>/<key> or s3://<warehouse>/volumes/<catalog>/<schema>/<volume>/<key>')


class VolumeCredentialsResponse(_Model):
    s3_path: str
    access_key_id: str
    secret_access_key: str
    session_token: str
    expires_at: datetime
    endpoint: str | None = None
    region: str | None = None
    path_style: bool = Field(default=True)


class VolumeExplanation(_Model):
    allowed: bool
    need: str
    via: str | None
    group: str | None
    privilege: str | None
    missing: str | None
    summary: str


class VolumeFile(_Model):
    name: str
    path: str
    kind: Literal['file', 'directory'] | str
    size_bytes: int | None
    modified_at: datetime | None


class VolumeFiles(_Model):
    items: list[VolumeFile]


class VolumeGrant(_Model):
    group: str
    privilege: str


class VolumeGrantInfo(_Model):
    group: str
    privilege: str
    granted_by: str
    granted_at: datetime


class VolumeImportIn(_Model):
    "A dbx-migrator bundle's volumes and grants for this catalog. ``source`` is the bundle's catalog that lands here\n(``<metastore alias>/<catalog>``); ``principals`` is the migrator's principal map for groups (``group:account/\nanalysts`` to ``SG-DataAnalysts``): a group it does not name gets nothing."

    source: str
    volumes: list[BundleVolumeIn] | None = None
    grants: list[BundleGrantIn] | None = None
    principals: dict[str, str] | None = None


class VolumeImportOut(_Model):
    created: list[str] = Field(description='Full names of the volumes made')
    existing: list[str] = Field(description="Full names of the bundle's volumes that were already here (kept)")
    grants_added: int
    grants_unchanged: int
    reported: list[VolumeImportReport]


class VolumeImportReport(_Model):
    "Volumes or grants not imported, by reason; never a name or a principal."

    reason: Literal['unreadable', 'other_source', 'external', 'name', 'duplicate', 'kind_not_imported', 'volume_not_imported', 'inherited', 'privilege_not_imported', 'person', 'unmapped_group', 'schema_not_found', 'not_permitted'] | str
    kind: Literal['volume', 'grant'] | str
    count: int


class VolumeInfo(_Model):
    volume_id: str
    name: str
    catalog_name: str
    schema_name: str
    full_name: str
    volume_type: Literal['MANAGED', 'EXTERNAL'] | str = Field(default='MANAGED')
    storage_location: str | None = Field(default=None, description='EXTERNAL: the storage location it sits in')
    storage_path: str | None = Field(default=None, description='EXTERNAL: its prefix below the storage location')
    comment: str | None
    owner_group: str | None
    privileges: list[str] = Field(description="The caller's privileges on the volume")
    read_only: bool = Field(description='The catalog is bound read-only to this workspace')
    created_at: datetime
    created_by: str
    actions: list[str] | None = Field(default=None, description='What the caller may call on the volume next (C18.2); when one volume is read')


class VolumePermissions(_Model):
    owner_group: str | None
    grants: list[VolumeGrantInfo]


class VolumePermissionsUpdate(_Model):
    grants: list[VolumeGrant] | None = None
    owner_group: str | None = None


class Volumes(_Model):
    items: list[VolumeInfo]


class WidgetIn(_Model):
    x: int = Field(default=0)
    y: int = Field(default=0)
    w: int = Field(default=6)
    h: int = Field(default=4)
    page_id: str
    kind: Literal['chart', 'table', 'text'] | str
    title: str = Field(default='', description="Empty: the chart's or the query's name")
    saved_query_id: str | None = Field(default=None, description='The saved query of a chart or a table')
    chart_id: str | None = Field(default=None, description="The saved query's chart, for a widget of kind chart")
    text: str = Field(default='', description='Markdown without HTML, for a widget of kind text')


class WidgetOut(_Model):
    id: str
    page_id: str
    kind: Literal['chart', 'table', 'text'] | str
    title: str
    saved_query_id: str | None
    chart_id: str | None
    text: str
    x: int
    y: int
    w: int
    h: int
    source_spec: dict[str, Any] | None = Field(default=None, description='The widget as the import described it')
    created_at: datetime
    updated_at: datetime


class WidgetPlace(_Model):
    x: int = Field(default=0)
    y: int = Field(default=0)
    w: int = Field(default=6)
    h: int = Field(default=4)
    widget_id: str
    page_id: str


class WidgetRun(_Model):
    values: dict[str, str | int | bool | list[str] | None] | None = Field(default=None, description="Values of the dashboard's filters by name, used for this run and not stored; left out: the default")


class WidgetUpdate(_Model):
    "A partial update: only the fields sent change; the kind stays. The dashboard's version comes in ``If-Match``."

    page_id: str | None = None
    title: str | None = None
    saved_query_id: str | None = None
    chart_id: str | None = None
    text: str | None = None
    x: int | None = None
    y: int | None = None
    w: int | None = None
    h: int | None = None


class WorkspaceCatalogCreate(_Model):
    "A catalog in the workspace: isolated and bound read-write there."

    name: str
    comment: str | None = None
    storage_location: str | None = None
    owner_group: str | None = Field(default=None, description="Default: the workspace's admin group")


class WorkspaceCatalogInfo(_Model):
    name: str
    home: bool
    binding: Literal['read_write', 'read_only'] | str
    isolation: Literal['open', 'isolated'] | str
    comment: str | None = None
    default: bool = Field(default=False)


class WorkspaceCatalogList(_Model):
    items: list[WorkspaceCatalogInfo]
    next_cursor: str | None = None


class WorkspaceComputeProfiles(_Model):
    workspace: str
    profiles: list[ComputeProfileInfo]
    missing: list[str] = Field(default=[], description='Bound profiles the deployment no longer declares; statements that name one are refused and the rest go to the default')
    warnings: list[str] = Field(default=[])


class WorkspaceCreate(_Model):
    slug: str
    display_name: str
    viewer_groups: list[str]
    admin_group: str | None = None
    external_id: str | None = Field(default=None, description='Your own label for it: unique, no grants')


class WorkspaceInfo(_Model):
    slug: str
    display_name: str
    home_catalog: str
    default_schema: str
    status: str
    viewer_groups: list[str]
    admin_group: str | None
    allowed_actions: list[str]
    actions: list[str] | None = Field(default=None, description='What the caller may call on the workspace next (C18.2); when one workspace is read')
    external_id: str | None = None
    default_catalog: str | None = Field(default=None, description='Where runs, notebooks and jobs that name no catalog start; None: the home catalog')
    run_scope_cap: Literal['bindings', 'listed', 'grants'] | str = Field(default='bindings', description="The widest catalog scope the workspace's admin may give a run (data-run-catalog-scope D3); data.admin sets it")


class WorkspaceJobInfo(_Model):
    name: str
    description: str | None
    run_as: str
    owner: str
    deployed: bool
    enabled: bool
    disabled_reason: str | None
    schedule: str | None
    timezone: str | None
    triggers: list[str]
    tasks: int
    consecutive_failures: int = Field(default=0)
    commit_sha: str | None = None
    target: str | None = Field(default=None, description='The bundle target it was deployed from')
    event_trigger: JobEventTriggerOut | None = None
    deployed_at: datetime | None = None
    next_fire_at: datetime | None
    last_run: JobRunInfo | None
    recent_runs: list[JobRunInfo] | None = Field(default=None, description="Its last runs, newest first, each with its tasks' status: in lists, and with expand=runs (`runs` of them)")
    managed_by: str | None = Field(default=None, description='`maintenance`: an entry the portal wrote and keeps (managed table maintenance, its tag managed_by); None for a job people wrote')
    privileges: list[str] | None = Field(default=None, description="The caller's on the job; when one job is read")
    project_privileges: list[str] | None = Field(default=None, description="The caller's on its project; idem")
    actions: list[str] | None = Field(default=None, description='What the caller may call on the job next (C18.2): update, run-now, update-permissions; when one job is read')
    notifications: dict[str, Any] | None = None
    health_seconds: int | None = Field(default=None, description='Its run duration warning')
    event_pending: JobEventPending | None = None
    task_graph: list[JobTaskOut] | None = Field(default=None, description='expand=task_graph')
    stats: JobRunStatsOut | None = Field(default=None, description='expand=stats: its runs of the last `days`')
    definition_yaml: str | None = Field(default=None, description='expand=definition: as it would read in project.yml')
    latest_run: JobRunInfo | None = Field(default=None, description='expand=latest_run: its newest run that has started (not `waiting`), with its task runs and the graph it ran, as jobs_runs_get answers it; null when none has')
    project: str
    project_name: str
    mine: bool = Field(description='The caller deployed it')
    active_runs: int
    can_run: bool = Field(description='CAN MANAGE RUN on the job: run now, cancel its runs')
    can_manage: bool = Field(description='CAN MANAGE on the job: pause, enable, its permissions')


class WorkspaceJobList(_Model):
    items: list[WorkspaceJobInfo]
    next_cursor: str | None = None


class WorkspaceJobRunInfo(_Model):
    run_id: str
    number: int
    trigger: str
    status: str = Field(description='One of waiting, queued, running (not ended) or succeeded, failed, cancelled, skipped, expired (ended). A run moves waiting, queued, running, then to one of the ended states. `waiting`: fired while the job was at max_concurrent_runs with its queue on; it has no task runs until a slot frees, then it is `queued`. `skipped`: it never started (at the limit without a queue, the queue full or too old, the job undeployed). `expired`: the identity the job runs as was lost (the job is disabled; `error` says why). A client should treat a state it does not know as not ended.')
    commit_sha: str
    run_as: str
    identity_kind: str | None = Field(default=None, description='What run_as names: owner or service_principal')
    started_by: str | None
    repair_of: str | None = Field(default=None, description='The run this one retries')
    job_parameters: dict[str, str]
    trigger_event: JobRunEventOut | None = None
    error: str | None
    error_code: str | None = Field(default=None, description='`outcome_unknown`: a write was sent and its outcome is unknown (data-outcome-unknown); the task is never retried. Check the table before you run it again')
    created_at: datetime
    started_at: datetime | None
    finished_at: datetime | None
    task_status: dict[str, str] | None = Field(default=None, description="Each task's status at its current attempt; in the job's run list")
    tasks: list[JobTaskRunInfo] | None = Field(default=None, description='Filled when one run is read')
    task_graph: list[JobTaskOut] | None = Field(default=None, description='The graph it ran; when one run is read')
    privileges: list[str] | None = Field(default=None, description="The caller's on the job; when one run is read")
    project_privileges: list[str] | None = Field(default=None, description="The caller's on the project; idem")
    actions: list[str] | None = Field(default=None, description='What the caller may call on the run next (C18.2): cancel, retry; when one run is read')
    project: str
    project_name: str
    job: str
    job_run_as: str = Field(description='What the job runs as: owner or service_principal')
    can_cancel: bool = Field(description='Not ended, and CAN MANAGE RUN on the job')


class WorkspaceJobRunList(_Model):
    items: list[WorkspaceJobRunInfo]
    next_cursor: str | None = None


class WorkspaceJobStats(_Model):
    days: int
    succeeded: int = Field(description='Runs of the jobs the caller may see that succeeded in the last `days`')


class WorkspaceList(_Model):
    items: list[WorkspaceInfo]
    next_cursor: str | None = None


class WorkspaceStorageOut(_Model):
    location: str | None
    size_bytes: int | None
    files: int | None
    tables_measured: int
    tables_unknown: int
    tables_unreadable: int
    truncated: bool


class WorkspaceSummaryOut(_Model):
    tables: int
    projects: int
    jobs: int
    quality: QualitySummary
    last_change: datetime | None
    truncated: bool


class WorkspaceUpdate(_Model):
    "Only what is sent changes. ``default_catalog``: one of the workspace's catalogs, or null for the home one.\nAny other field is refused (422), so a client never takes an ignored field for a change."

    default_catalog: str | None = None


for _m in (AccessExplainOut, AccountIdp, AccountOut, AccountSession, AccountSessionOut, AlertOut, AlertStatus, Alerts, AssignedTagOut, AuditEvents, AuditIngestOut, BundleEntryOut, BundleGrantIn, BundleTargetOut, BundleVolumeIn, CatalogBindingInfo, CatalogBindingList, CatalogBindingUpdate, CatalogCreate, CatalogGrantsOut, CatalogInfo, CatalogList, CatalogScope, CatalogUpdate, ChangeIn, ChartSpec, CheckOut, ClassificationSuggestionOut, ClassificationSuggestions, ClassificationUpdate, ColumnInfo, ColumnQualityOut, ColumnRef, ColumnSchema, ColumnStatsOut, ColumnTagEvent, ColumnTagHistory, ComputeProfileAdmin, ComputeProfileInfo, ComputeProfilesBind, ComputeProfilesOut, ConfigComputeProfile, ConfigInfo, ConflictingMaskOut, ContractListItem, ContractOut, ContractPut, ContractStatusOut, CoverageEntry, DashboardImport, DashboardImported, DashboardIn, DashboardList, DashboardOut, DashboardUpdate, DashboardWidgetList, DashboardWidgetResult, DatabricksCoverage, DbcNotebookOut, DbtImportOut, DbtPackageVersionOut, DbtPackageVersions, DeadLetterOut, DeadLetters, Definition, Deliveries, DeliveryOut, DependencyFindingOut, DependencyFindingsOut, DependencyNoteOut, DeploymentIn, DeploymentOut, DeploymentValidateIn, DeploymentValidateOut, DestinationOut, DestinationWrite, DestroyOut, DetectionRunOut, DigestOut, DigestWorkspace, DriftOut, EmailTarget, EnvironmentExceptions, EnvironmentFindings, EnvironmentInfo, EnvironmentLock, EnvironmentLog, EnvironmentRef, EnvironmentSave, ErrorInfo, EventDetail, EventOut, ExceptionIn, ExceptionInfo, ExecutedRows, ExplainMaskOut, ExplainOut, ExplainRowFilterOut, ExportCheck, ExternalPolicyMove, ExternalPolicyMoveIn, FileUsageList, FileUsageOut, FlightSqlHost, FromDbt, GatewayAuditOut, GitCredentialOut, GitOAuthComplete, GitOAuthStartOut, GitProviderOut, GitProviders, GitToken, Given, GlossaryImport, GlossaryTermCreate, GlossaryTermHistory, GlossaryTermStatus, GlossaryTermUpdate, GlossaryTerms, GovernanceChange, GovernanceChanges, GrantJobOut, GrantOut, GroupInfo, Groups, HistoryEntry, HistoryEntryList, IdentityRemovedOut, ImpactItemOut, ImpactOut, ImportDataset, ImportOut, ImportPage, ImportSql, ImportWidget, InactiveOut, InboxItem, InboxOut, IngestLedgerItem, IngestLedgerList, IngestLedgerSummary, IngestOut, ItemChangeOut, JobBuilderCheckIn, JobBuilderCheckOut, JobBuilderExportIn, JobBuilderExportOut, JobBuilderImportIn, JobBuilderImportOut, JobBuilderJobOut, JobEventPending, JobEventTriggerOut, JobEventTypeOut, JobForEachOut, JobGrantIn, JobGrantOut, JobInfo, JobList, JobPermissionsIn, JobPermissionsOut, JobRunEventOut, JobRunInfo, JobRunList, JobRunStatsOut, JobTaskOut, JobTaskRunInfo, JobUpdate, JobsConsentComplete, JobsConsentStartOut, JobsDeployOut, JobsIdentityOut, JobsProblemOut, JobsRevokedOut, JobsSummaryOut, LastDeliveryOut, LastReadOut, LastRefresh, Limits, LimitsOut, LineageColumnChangeOut, LineageColumnEdgeOut, LineageEdgeOut, LineageGraphOut, LineageJobOut, LineageJobSqlOut, LineageNodeOut, LineageStatusOut, LineageTableColumnOut, LineageTableOut, LinkOut, Maintenance, MaskChangeOut, MaskConflictOut, MaskOut, MaskedSource, MeOut, MoveReason, MovedGrant, MyGitCredentials, MySecrets, NodeQualityOut, NotificationsOut, OneOffJobRunCreate, OneOffJobRunInfo, OperatorMetric, OwnerOut, PageIn, PageOut, PermissionsChangeItem, PermissionsInfo, PermissionsOut, PermissionsUpdate, PreviewOut, PrincipalIn, PrincipalOut, PrivilegeAssignment, PrivilegeExplainOut, ProducerCreate, ProducerCreatedOut, ProducerOut, Producers, ProfileOut, ProfileSummaryOut, ProjectActionEstimateOut, ProjectActionOut, ProjectActionResult, ProjectActionRun, ProjectActions, ProjectBranchCreate, ProjectBranchGitOut, ProjectBranchName, ProjectBranchOut, ProjectCommit, ProjectCommitCreate, ProjectCommitOut, ProjectCreate, ProjectCreated, ProjectDbcImportOut, ProjectDbtEdge, ProjectDbtGraph, ProjectDbtNode, ProjectDetail, ProjectDiff, ProjectDiffOut, ProjectDocsTicket, ProjectEnvironments, ProjectExplainOut, ProjectFileCreate, ProjectFileOut, ProjectFileSave, ProjectFiles, ProjectGrantIn, ProjectGrantOut, ProjectHead, ProjectHistory, ProjectInfo, ProjectLastRun, ProjectList, ProjectParamOut, ProjectPermissionsOut, ProjectPermissionsSet, ProjectPullOut, ProjectRunArtifact, ProjectRunInfo, ProjectRunList, ProjectScaffoldOut, ProjectTreeEntry, ProjectUpdate, ProjectUpdated, PropertyOut, QualityRunCreate, QualityRuns, QualitySummary, QueryEngine, QueryEngines, QueryItemOut, QueryOut, QueryStatsOut, ReasonOut, RecentOut, RefreshRun, RefreshSource, RefreshedStatus, RefreshedTableIn, RefreshedTableInfo, RefreshedTableList, RemoteBranch, RemoteBranches, RemovedOut, ResultManifest, ResultPage, RowFilterOut, RuleOut, RunAsGrantOut, RunCatalogScope, RunCatalogScopeInfo, RunNow, RunOut, RunScopeCapIn, RunScopeCapOut, RunSummaryOut, SampleColumn, SampleInfo, SampleQuestion, SavedChartIn, SavedChartList, SavedChartOut, SavedChartUpdate, SavedQueryIn, SavedQueryList, SavedQueryOut, SavedQueryUpdate, Schedule, SchemaCreate, SchemaInfo, SchemaList, SearchGroup, SearchHit, SearchOut, SearchResults, SearchTable, SearchTerm, SecretExplainOut, SecretGrantIn, SecretGrantOut, SecretOut, SecretPermissionsOut, SecretPermissionsUpdate, SecretRewrapOut, SecretScopeCreate, SecretScopeOut, SecretScopes, SecretUseOut, SecretValue, Secrets, SelectAdminMissing, SelectBackfillOut, SelectCatalog, SelectCoverageOut, SelectMissing, SessionPackages, SessionPip, ShortSecretOut, ShortSecrets, SlaOut, SnapshotInfo, SnapshotList, SourceQualityOut, SpaceColumn, SpaceImport, SpaceImported, SpaceIn, SpaceList, SpaceOut, SpaceSummary, SpaceTable, SpaceTerm, SpaceUpdate, SparkOut, SqeOut, SqlAlertEvaluationList, SqlAlertEvaluationOut, SqlAlertIn, SqlAlertList, SqlAlertOut, SqlAlertUpdate, SqlEndpoint, SqlEndpointAuth, StatementColumn, StatementExecute, StatementExplain, StatementFailure, StatementInfo, StatementSubmit, StatementTranspile, StorageLocationGrant, StorageLocationGrantInfo, StorageLocationIn, StorageLocationInfo, StorageLocationList, StorageLocationPatch, StorageLocationPermissions, StorageLocationPermissionsUpdate, StorageNotificationsOut, StrayOut, StraysOut, StraysRemove, SubjectEraseOut, SubjectExportOut, SuggestionOut, SuggestionSourceOut, SuggestionsApply, SuggestionsOut, SystemComputeProfileOut, SystemJobRunOut, SystemKernelOut, SystemOut, SystemRunOut, SystemTagOut, TableAbout, TableAccess, TableContracts, TableInfo, TableLineageCounts, TableList, TableOverview, TableSummary, TableTermOut, TableTerms, TableWriter, TagOnColumnOut, TagOut, TagsOut, TemplateOut, TemplateRepoChange, TemplateRepoCreate, TemplateRepoOut, TemplateRepos, TemplateTypeOut, TemplatesOut, TermOut, TermVersionOut, TestOut, TranspileOut, TranspileReason, TranspiledStatement, TrustedQuery, TrustedResult, TrustedRun, Unmapped, Upload, UploadFromProject, UploadFromVolume, UploadLoad, Uploads, UpstreamProblemOut, UpstreamProblemsOut, VerificationOut, VerificationRun, VerifyOut, VerifyStartedOut, ViewInfo, ViewList, ViewRepresentation, VolumeCreate, VolumeCredentialsRequest, VolumeCredentialsResponse, VolumeExplanation, VolumeFile, VolumeFiles, VolumeGrant, VolumeGrantInfo, VolumeImportIn, VolumeImportOut, VolumeImportReport, VolumeInfo, VolumePermissions, VolumePermissionsUpdate, Volumes, WidgetIn, WidgetOut, WidgetPlace, WidgetRun, WidgetUpdate, WorkspaceCatalogCreate, WorkspaceCatalogInfo, WorkspaceCatalogList, WorkspaceComputeProfiles, WorkspaceCreate, WorkspaceInfo, WorkspaceJobInfo, WorkspaceJobList, WorkspaceJobRunInfo, WorkspaceJobRunList, WorkspaceJobStats, WorkspaceList, WorkspaceStorageOut, WorkspaceSummaryOut, WorkspaceUpdate):
    _m.model_rebuild()
