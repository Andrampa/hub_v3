import { HUB_ORIGIN } from '../lib/hubOrigin'
import { microdataLicenceText } from './microdataLicence'
import { formatNumber } from '../lib/format'
import { fetchValidatedSurveyKeys } from './monitoring'
import {
  deepLinkFields, fetchDatasetDefinition, fetchGrantDatasetDefinition,
  csvCell, CSV_TEXT_NEUTRALISATION, usableFields, type DatasetDefinition,
} from './dataExplorer'
import { DOCUMENTATION_RESOURCES, GENERATIONS, TEST_DATA_DOCUMENTATION_NOTE, documentationForData, resourceLink, type ProtectedRequester } from './protectedData'
import { compressInWorker, type BundleProgress } from './surveyBundle'
import { isWithheld, visibilityClause, withVisibility } from './visibility'
import type { MicrodataComponent, MicrodataSurvey, MicrodataSurveyComponent } from './microdataSurveyAccess'
import {
  labelPlan, labelRow, labelStatus, labelStatusText, valueLabelsCsv,
  type AuditedDomains, type LabelPlan, type LabelStatus, type MicrodataValues,
  type UnlabelledCodes, type ValueLabelSource,
} from './microdataLabels'

export const MICRODATA_SURVEY_LIMIT = 10

/**
 * Validated against live V2 ten-survey and V3 two-table browser probes on 2026-09-23.
 * `uncompressedBytes` counts every data CSV written, coded and labelled alike;
 * `sourceTables` limits the tables read, and "Both" writes two CSVs per table.
 */
export const MICRODATA_PACKAGE_BUDGET: MicrodataPackageBudget = {
  records: 50_000,
  uncompressedBytes: 40_000_000,
  sourceTables: 20,
}

/** The builder checks both counted rows and actual encoded bytes before emitting an archive. */
export interface MicrodataPackageBudget {
  records: number
  uncompressedBytes: number
  sourceTables: number
}

/**
 * One folder per survey (the default), or one folder per questionnaire
 * generation whose CSVs stack the rows of every selected survey.
 */
export type MicrodataLayout = 'per-survey' | 'combined-by-generation'

/** CSV files a package writes for each source table. */
export function outputFilesPerTable(values: MicrodataValues = 'codes') {
  return values === 'both' ? 2 : 1
}

export interface MicrodataBundleOptions {
  surveys: MicrodataSurvey[]
  includeV3Optional: boolean
  contributor: boolean
  /** Coded values (default), domain labels in place of codes, or both files. */
  values?: MicrodataValues
  /** Separate survey folders (default) or survey rows combined per generation. */
  layout?: MicrodataLayout
  requester: ProtectedRequester
  budget: MicrodataPackageBudget
  signal?: AbortSignal
  onProgress?: (progress: BundleProgress) => void
  zip?: (files: Record<string, Uint8Array>, signal?: AbortSignal) => Promise<Uint8Array>
  now?: () => Date
  /** Injected for tests; production always re-resolves the current ArcGIS item. */
  resolve?: (component: MicrodataSurveyComponent, requester: ProtectedRequester) => Promise<DatasetDefinition>
  /** Injected for tests; production reads `src/data/auditedDomains.json`. */
  audit?: AuditedDomains
  /** Release the previous complete part while a new survey's CSV grows. */
  onEncodedBytes?: (bytes: number) => Promise<void>
  /** Whole-survey parts enforce budgets individually, not on the selection total. */
  splitParts?: boolean
  /** Informational bounded sample; never a byte authorization gate. */
  estimateSize?: boolean
}

interface DataFileManifest {
  path: string
  survey_key: string
  generation: string
  component: MicrodataComponent
  authorizing_source: 'master' | 'grant'
  item_id: string
  layer_id: number
  layer_name: string
  /** The columns that identify each row's survey, so combined files stay attributable. */
  country_field: string
  round_field: string
  item_modified?: string
  query_endpoint: string
  query_parameters: Record<string, string>
  record_count: number
  test_data: boolean
  values: 'coded' | 'labelled'
  label_source?: 'arcgis_domains'
  labelled_fields?: string[]
  fields_without_domain?: string[]
  ambiguous_domains?: string[]
  unlabelled_codes?: Record<string, UnlabelledCodes>
}

interface ValueLabelManifest {
  survey_key: string
  component: MicrodataComponent
  item_id: string
  status: 'verified' | 'unverified'
  reason?: string
  basis?: string
  audited_at?: string
}

interface SurveyManifest {
  key: string
  country: string
  adm0_iso3: string
  round: number
  generation: MicrodataSurvey['generation']
  folder: string
}

interface PackageManifest {
  layout: MicrodataLayout
  surveys: SurveyManifest[]
  files: DataFileManifest[]
  value_labels: ValueLabelManifest[]
  [key: string]: unknown
}

interface ResolvedComponent {
  survey: MicrodataSurvey
  component: MicrodataSurveyComponent
  definition: DatasetDefinition
  where: string
  countryField: string
  roundField: string
  count: number
  labels: LabelStatus
}

function assertLive(signal?: AbortSignal) {
  if (signal?.aborted) throw new Error('The microdata package was cancelled.')
}

function isoDate(date: Date) {
  return date.toISOString().slice(0, 10)
}

/** The label mapping file; test packages mark every CSV name, not only folders. */
function valueLabelsName(testData: boolean) {
  return `${testData ? 'TEST_DATA_' : ''}value_labels.csv`
}

function surveyFolder(survey: MicrodataSurvey) {
  return `${survey.testData ? 'TEST_DATA_' : ''}${survey.adm0Iso3}_R${String(survey.round).padStart(2, '0')}_${survey.generation}`
}

function chosenComponents(survey: MicrodataSurvey, includeOptional: boolean) {
  const required = survey.generation === 'v3' ? 'mandatory' : 'household'
  const mandatory = survey.components.find((component) => component.component === required)
  if (!mandatory) throw new Error(`${survey.countryName} round ${survey.round} has no accessible ${required} table.`)
  if (survey.generation !== 'v3' || !includeOptional) return [mandatory]
  const optional = survey.components.find((component) => component.component === 'optional')
  if (!optional) throw new Error(`${survey.countryName} round ${survey.round} has no accessible optional table.`)
  if (optional.source !== mandatory.source
    || (optional.source === 'grant' && optional.grantId !== mandatory.grantId)) {
    throw new Error(`${survey.countryName} round ${survey.round} has no optional table from the same authorized source as its mandatory table.`)
  }
  return [mandatory, optional]
}

async function resolveCurrent(component: MicrodataSurveyComponent, requester: ProtectedRequester) {
  return component.source === 'grant'
    ? fetchGrantDatasetDefinition(component.itemId, requester)
    : fetchDatasetDefinition(component.itemId, requester)
}

function componentWhere(survey: MicrodataSurvey, definition: DatasetDefinition, contributor: boolean) {
  const fields = deepLinkFields(definition.layer.fields)
  if (!fields.country || !/iso3/i.test(fields.country.name) || !fields.round) {
    throw new Error('The household table no longer exposes its country code and round fields.')
  }
  const visibility = visibilityClause(definition.layer, contributor, 'microdata', definition.resource.releaseFiltered)
  if (isWithheld(visibility)) throw new Error('This household table has no release flag, so it is available to Contributors only.')
  const where = withVisibility(
    `${fields.country.name} = '${survey.adm0Iso3.replaceAll("'", "''")}' AND ${fields.round.name} = ${survey.round}`,
    visibility,
  )
  return { where, countryField: fields.country.name, roundField: fields.round.name }
}

function validateResolvedSource(survey: MicrodataSurvey, component: MicrodataSurveyComponent, definition: DatasetDefinition) {
  if (definition.resource.id !== component.itemId || definition.resource.version !== survey.generation) {
    throw new Error(`${survey.countryName} round ${survey.round} changed source or questionnaire version. Refresh access and try again.`)
  }
  if (component.source === 'grant') {
    const grant = definition.grant
    if (!grant || !grant.bulkExportEnabled) throw new Error('Bulk export is not enabled for this grant.')
    if (grant.grantId !== component.grantId) throw new Error('This grant changed. Refresh access and try again.')
    if (!grant.surveyScope.some((scope) => scope.adm0_iso3 === survey.adm0Iso3 && scope.round === survey.round)) {
      throw new Error(`${survey.countryName} round ${survey.round} is no longer in this grant.`)
    }
    const expected = component.component === 'household' ? 'legacy'
      : component.component === 'mandatory' ? 'core' : 'optional'
    if (grant.component !== expected) throw new Error('The grant component changed. Refresh access and try again.')
  }
}

function documentationText(survey: MicrodataSurvey, included: MicrodataComponent[]) {
  return generationDocumentationText(survey.generation,
    [`Household microdata documentation — ${survey.countryName}, round ${survey.round}`], included, survey.testData)
}

function generationDocumentationText(generationId: MicrodataSurvey['generation'], heading: string[], included: MicrodataComponent[], testData: boolean) {
  const generation = GENERATIONS[generationId]
  const documents = documentationForData(generationId, testData).filter((resource) => (
    resource.audience === 'microdata' || resource.audience === 'both'
  ))
  const lines = [
    ...heading,
    `Questionnaire: ${generation.label} (${generation.name})`,
    `Included tables: ${included.join(', ')}`,
    '',
    'Field descriptions and codebook',
  ]
  if (documents.length) {
    lines.push(...documents.map((resource) => `- ${resource.fallbackTitle}: ${resourceLink(resource)}`))
  } else if (testData) {
    lines.push(...TEST_DATA_DOCUMENTATION_NOTE)
  } else {
    lines.push(`No field descriptions or codebook have been published for ${generation.label} yet.`,
      'Do not use an earlier generation\'s codebook in their place.')
  }
  if (generationId === 'v3' && !testData) {
    lines.push('', 'ArcGIS limits value labels to 255 characters. The V3 codebook contains the full wording of longer labels.')
  }
  if (generationId === 'v3') {
    lines.push('', 'V3 mandatory and optional tables are separate. To combine them for analysis,',
      'join on adm0_iso3 + round + survey_id. Optional questions were not asked in every survey;',
      'an absent optional row is not the same as a household non-response.')
  }
  lines.push('', `Data access guide: ${HUB_ORIGIN}/data/guide`)
  return `${lines.join('\n')}\n`
}

/** A live, authorization-aware count; no household rows are retained. */
export async function preflightMicrodataPackage(options: Omit<MicrodataBundleOptions, 'budget'> & { budget?: MicrodataPackageBudget }) {
  const { surveys, signal, onProgress } = options
  // Every request this check makes carries the cancellation, including the item
  // and service lookups inside source resolution, which take no signal of their own.
  const requester: ProtectedRequester = (url, params, requestOptions) => (
    options.requester(url, params, { ...requestOptions, signal: requestOptions?.signal || signal })
  )
  if (!surveys.length) throw new Error('Select at least one microdata survey.')
  if (surveys.length > MICRODATA_SURVEY_LIMIT || new Set(surveys.map((survey) => survey.key)).size !== surveys.length) {
    throw new Error(`Select no more than ${MICRODATA_SURVEY_LIMIT} distinct surveys in one microdata package.`)
  }
  if (new Set(surveys.map((survey) => survey.testData)).size > 1) {
    throw new Error('Test data and production microdata cannot share one package.')
  }
  if (surveys.some((survey) => survey.testData && !options.contributor)) {
    throw new Error('V3 test microdata is available to Contributors only.')
  }
  if (surveys.some((survey) => survey.generation === 'v3' && !survey.testData)
    && !DOCUMENTATION_RESOURCES.some((resource) => resource.version === 'v3' && (resource.audience === 'microdata' || resource.audience === 'both'))) {
    throw new Error('V3 production microdata requires its own field descriptions and codebook before packaging.')
  }
  const chosen = surveys.flatMap((survey) => chosenComponents(survey, options.includeV3Optional)
    .map((component) => ({ survey, component })))
  if (options.budget && !options.splitParts && chosen.length > options.budget.sourceTables) {
    throw new Error(`This selection reads ${chosen.length} tables; one package can read ${options.budget.sourceTables}. Select fewer surveys.`)
  }

  if (!options.contributor) {
    const validated = await fetchValidatedSurveyKeys(signal).catch(() => null)
    assertLive(signal)
    if (!validated) throw new Error('The survey register could not be checked. No package was created.')
    if (surveys.some((survey) => !validated.has(`${survey.adm0Iso3}:${survey.round}`))) {
      throw new Error('A selected survey is no longer validated for release. Refresh your selection and try again.')
    }
  }

  const resolved: ResolvedComponent[] = []
  let recordCount = 0
  // Counting and size sampling are separate phases of one total, so progress
  // never reports the check finished while samples are still being read.
  const total = chosen.length * (options.estimateSize ? 2 : 1)
  for (const [index, { survey, component }] of chosen.entries()) {
    assertLive(signal)
    onProgress?.({ stage: 'reading-schema', completed: index, total,
      label: `${survey.countryName} round ${survey.round}` })
    const definition = await (options.resolve || resolveCurrent)(component, requester)
    assertLive(signal)
    validateResolvedSource(survey, component, definition)
    const { where, countryField, roundField } = componentWhere(survey, definition, options.contributor)
    const countResponse = await requester<{ count?: number }>(`${definition.layerUrl}/query`, {
      where, returnCountOnly: 'true', returnGeometry: 'false',
    }, { signal })
    const count = countResponse.count || 0
    recordCount += count
    if (options.budget && !options.splitParts && recordCount > options.budget.records) {
      throw new Error(`This package would hold ${formatNumber(recordCount)} records, above its measured ${formatNumber(options.budget.records)}-record limit.`)
    }
    // The audit covers released tables only, so test data (early V3) stays coded.
    const labels: LabelStatus = survey.testData
      ? { verified: false, reason: 'not_audited', fields: [] }
      : await labelStatus(survey.generation, component.component, component.source,
        component.itemId, definition.layer.fields, options.audit)
    resolved.push({ survey, component, definition, where, countryField, roundField, count, labels })
    onProgress?.({ stage: 'counting', completed: index + 1, total })
  }
  const values = options.values || 'codes'
  if (options.splitParts && options.budget) {
    for (const survey of surveys) {
      const entries = resolved.filter((entry) => entry.survey.key === survey.key)
      if (entries.reduce((sum, entry) => sum + entry.count, 0) > options.budget.records
        || entries.length > options.budget.sourceTables) {
        throw new Error(`${survey.countryName} round ${survey.round} alone exceeds a part's record or table limit. No partial survey is offered.`)
      }
    }
  }
  const unverified = resolved.filter((entry) => !entry.labels.verified)
  if (values !== 'codes' && unverified.length) {
    const detail = unverified.map(({ survey, component, labels }) => (
      `${survey.countryName} round ${survey.round} ${component.component}: ${labelStatusText(labels)}`
    )).join('; ')
    throw new Error(`Labels cannot be verified for this selection (${detail}). Choose coded values, or remove these surveys.`)
  }
  let estimatedBytes: number | undefined
  if (options.estimateSize) {
    estimatedBytes = 0
    for (const [index, entry] of resolved.entries()) {
      assertLive(signal)
      onProgress?.({ stage: 'counting', completed: chosen.length + index, total,
        label: `Estimating size · ${entry.survey.countryName} round ${entry.survey.round}` })
      const columns = usableFields(entry.definition.layer.fields).map((field) => field.name)
      const plan = labelPlan(entry.definition.layer.fields, columns)
      const sample = await requester<{ features?: Array<{ attributes: Record<string, unknown> }> }>(`${entry.definition.layerUrl}/query`, {
        where: entry.where, outFields: '*', returnGeometry: 'false', resultRecordCount: '30',
        orderByFields: entry.definition.layer.objectIdField ? `${entry.definition.layer.objectIdField} ASC` : undefined,
      }, { signal }).catch(() => { assertLive(signal); return undefined })
      if (!sample || (entry.count > 0 && !sample.features?.length)) { estimatedBytes = undefined; break }
      const rows = sample.features || []
      const encode = new TextEncoder()
      for (const mode of values === 'both' ? ['codes', 'labels'] : [values]) {
        const sampleBytes = rows.reduce((bytes, { attributes }) => {
          const row = mode === 'labels' ? labelRow(attributes, plan, {}) : attributes
          return bytes + encode.encode(`\r\n${columns.map((column) => csvCell(row[column])).join(',')}`).byteLength
        }, 0)
        estimatedBytes += encode.encode(`\uFEFF${columns.join(',')}`).byteLength
          + (rows.length ? sampleBytes / rows.length * entry.count * 1.2 : 0)
      }
    }
  }
  // Combined CSVs are one per generation, table and column set. The count
  // assumes the selection fits one part, since each part combines its own surveys.
  const tableFiles = options.layout === 'combined-by-generation'
    ? new Set(resolved.map(({ survey, component, definition }) => JSON.stringify([survey.generation, component.component,
      usableFields(definition.layer.fields).map((field) => field.name)]))).size
    : chosen.length
  return {
    resolved, recordCount, sourceTableCount: chosen.length,
    outputFileCount: tableFiles * outputFilesPerTable(values),
    estimatedBytes,
  }
}

type RowTransform = (attributes: Record<string, unknown>) => Record<string, unknown>

const MEMORY_BUDGET_ERROR = 'This package exceeds its CSV byte limit (browser-memory budget). Choose coded or labelled values instead of both, or narrow the survey selection.'

/**
 * Encode bounded pages so a full household table is never materialized as one
 * row array. Each page is fetched once and written to every requested output,
 * so coded and labelled files share rows and order by construction.
 */
async function fetchBoundedCsv(
  definition: DatasetDefinition, where: string, columns: string[], expectedCount: number,
  requester: ProtectedRequester, remainingBytes: number, signal: AbortSignal | undefined,
  transforms: Array<RowTransform | undefined>,
  onEncodedBytes?: (bytes: number) => Promise<void>,
) {
  const encoder = new TextEncoder()
  const outputs = transforms.map((transform) => ({ transform, chunks: [encoder.encode(`\uFEFF${columns.join(',')}`)] }))
  let bytes = outputs.reduce((total, output) => total + output.chunks[0].byteLength, 0)
  if (bytes > remainingBytes) throw new Error(MEMORY_BUDGET_ERROR)
  const pageSize = Math.min(definition.layer.maxRecordCount || 100, 100)
  let offset = 0
  while (offset < expectedCount) {
    assertLive(signal)
    const requested = Math.min(pageSize, expectedCount - offset)
    const response = await requester<{ features?: Array<{ attributes: Record<string, unknown> }> }>(
      `${definition.layerUrl}/query`, {
        where, outFields: '*', returnGeometry: 'false',
        resultOffset: String(offset), resultRecordCount: String(requested),
        orderByFields: definition.layer.objectIdField ? `${definition.layer.objectIdField} ASC` : undefined,
      }, { signal },
    )
    const rows = response.features || []
    if (!rows.length || rows.length > requested) throw new Error('The household service returned an incomplete or invalid page. No package was created.')
    for (const output of outputs) {
      const chunk = encoder.encode(`\r\n${rows.map(({ attributes }) => {
        const row = output.transform ? output.transform(attributes) : attributes
        return columns.map((column) => csvCell(row[column])).join(',')
      }).join('\r\n')}`)
      bytes += chunk.byteLength
      if (bytes > remainingBytes) throw new Error(MEMORY_BUDGET_ERROR)
      await onEncodedBytes?.(bytes)
      output.chunks.push(chunk)
    }
    offset += rows.length
  }
  const csvs = outputs.map(({ chunks }) => {
    const csv = new Uint8Array(chunks.reduce((total, chunk) => total + chunk.byteLength, 0))
    let cursor = 0
    for (const chunk of chunks) { csv.set(chunk, cursor); cursor += chunk.byteLength }
    return csv
  })
  return { csvs, rowCount: offset }
}

function readmeText({ now, surveyCount, fileCount, recordCount, testData, values, valueLabels, layout, partNumber }: {
  now: Date; surveyCount: number; fileCount: number; recordCount: number
  testData: boolean; values: MicrodataValues; valueLabels: ValueLabelManifest[]; layout: MicrodataLayout; partNumber?: number
}) {
  const combined = layout === 'combined-by-generation'
  const unverifiedLabels = valueLabels.filter((entry) => entry.status === 'unverified')
  return [
    `DIEM household microdata${partNumber ? ` - part ${partNumber}` : ''}`,
    '========================',
    `Generated: ${now.toISOString()}`,
    `Surveys: ${surveyCount}; data files: ${fileCount}; records: ${formatNumber(recordCount)}`,
    testData ? 'TEST DATA — simulated records for infrastructure review; do not cite as survey results.' : null,
    ...(combined ? [
      'Surveys are combined by questionnaire generation: each generation folder has one CSV per table, with the rows of',
      `every survey${partNumber ? ' in this part' : ''} stacked in the order of ${testData ? 'TEST_DATA_' : ''}surveys.csv. adm0_iso3 and round identify each row's survey.`,
      'Different generations are never combined. Tables whose columns differ (for example a temporary-grant view exposing',
      'fewer fields) are written to a separate numbered file rather than reshaped. manifest.json lists every survey slice',
      'in each file with its source, query and record count.',
      'Read each generation folder\'s documentation_and_metadata.txt for version-matched field descriptions and codebook links.',
    ] : ['Each survey has its own folder. Read its documentation_and_metadata.txt for version-matched field descriptions and codebook links.']),
    'V3 mandatory and optional CSVs are separate; join on adm0_iso3 + round + survey_id if needed.',
    partNumber ? 'This part contains only the complete surveys listed in manifest.json. Other selected surveys may be in other parts.' : 'All requested surveys and components are included. No partial package is returned.',
    'Use is subject to LICENCE.txt: confidentiality, research and statistical purposes only, no redistribution, and citation.',
    CSV_TEXT_NEUTRALISATION,
    '',
    'Values and labels',
    '-----------------',
    values === 'codes' ? 'Data files hold coded values.'
      : values === 'labels' ? 'Data files ending in _labelled.csv replace coded values with their labels.'
        : 'Each table is written twice: coded values, and a _labelled.csv copy with the same columns, rows and row order.',
    'Labels come from the coded-value domains on the ArcGIS layers, which DIEM maintains as the authoritative value labels.',
    'They are used only where those domains match the audited version; manifest.json records the audit basis per table.',
    'Where the published codebook wording differs, the labels in this package take precedence.',
    'In a labelled file, a code with no label is kept as the raw code, and empty values stay empty. manifest.json lists,',
    'per labelled file, the fields labelled, fields without a domain, and any unlabelled codes.',
    `Each ${combined ? 'generation' : 'survey'} folder has ${valueLabelsName(testData)} (component, item_id, layer_id, variable, code, label) for verified tables.`,
    unverifiedLabels.length
      ? `${valueLabelsName(testData)} omits tables whose labels could not be verified: ${unverifiedLabels.map((entry) => `${entry.survey_key} ${entry.component} (${entry.reason})`).join('; ')}. It is not a codebook for them.`
      : null,
    '',
  ].filter((line) => line !== null).join('\n')
}

/** Where a CSV's BOM and header line end, which is where its first row separator begins. */
function headerLength(csv: Uint8Array) {
  for (let index = 0; index < csv.length - 1; index += 1) {
    if (csv[index] === 13 && csv[index + 1] === 10) return index
  }
  return csv.length
}

function concatBytes(chunks: Uint8Array[]) {
  const joined = new Uint8Array(chunks.reduce((total, chunk) => total + chunk.byteLength, 0))
  let cursor = 0
  for (const chunk of chunks) { joined.set(chunk, cursor); cursor += chunk.byteLength }
  return joined
}

/**
 * Rewrites complete survey folders as one folder per questionnaire generation.
 *
 * Only slices with the same generation, table, values and exact header share a
 * CSV, so V2 and V3 never mix and no column is reshaped. Rows are appended
 * byte for byte in survey order, and every slice keeps its own manifest entry
 * (path, source, query, record count) pointing at the file that holds it.
 */
function combineByGeneration(files: Record<string, Uint8Array>, manifest: PackageManifest) {
  const decoder = new TextDecoder()
  const encode = (text: string) => new TextEncoder().encode(text)
  const prefix = manifest.test_data === true ? 'TEST_DATA_' : ''
  const output: Record<string, Uint8Array> = {}
  for (const [path, bytes] of Object.entries(files)) if (!path.includes('/')) output[path] = bytes
  const groups = new Map<string, { path: string; chunks: Uint8Array[] }>()
  const numbered = new Map<string, number>()
  const combinedFiles = manifest.files.map((entry) => {
    const csv = files[entry.path]
    const split = headerLength(csv)
    const header = decoder.decode(csv.subarray(0, split)).replace(/^﻿/, '')
    const columns = header.split(',')
    if (!columns.includes(entry.country_field) || !columns.includes(entry.round_field)) {
      throw new Error(`${entry.survey_key} cannot be combined because its rows do not carry ${entry.country_field} and ${entry.round_field}. Choose separate survey folders.`)
    }
    const key = JSON.stringify([entry.generation, entry.component, entry.values, header])
    let group = groups.get(key)
    if (group) {
      group.chunks.push(csv.subarray(split))
    } else {
      const stem = `${prefix}DIEM_${entry.generation}_household${entry.generation === 'v3' ? `_${entry.component}` : ''}`
      const number = (numbered.get(`${stem}|${entry.values}`) || 0) + 1
      numbered.set(`${stem}|${entry.values}`, number)
      group = { path: `${prefix}${entry.generation}/data/${stem}${number > 1 ? `_columns${number}` : ''}${entry.values === 'labelled' ? '_labelled' : ''}.csv`, chunks: [csv] }
      groups.set(key, group)
    }
    return { ...entry, path: group.path }
  })
  for (const { path, chunks } of groups.values()) output[path] = concatBytes(chunks)

  for (const generation of [...new Set(manifest.surveys.map((survey) => survey.generation))]) {
    const folder = `${prefix}${generation}`
    const surveys = manifest.surveys.filter((survey) => survey.generation === generation)
    const rows = [['survey_key', 'country', 'adm0_iso3', 'round', 'generation'],
      ...surveys.map((survey) => [survey.key, survey.country, survey.adm0_iso3, survey.round, survey.generation])]
    output[`${folder}/${prefix}surveys.csv`] = encode(`﻿${rows.map((row) => row.map(csvCell).join(',')).join('\r\n')}\r\n`)
    const included = [...new Set(manifest.files.filter((file) => file.generation === generation).map((file) => file.component))]
    output[`${folder}/documentation_and_metadata.txt`] = encode(generationDocumentationText(generation, [
      `Household microdata documentation — ${GENERATIONS[generation].label} surveys combined`,
      `Surveys: ${surveys.map((survey) => `${survey.country} round ${survey.round}`).join('; ')}`,
    ], included, Boolean(prefix)))
    // Surveys read from the same table carry identical mappings, so each distinct
    // body is kept once. Bodies are compared whole: a label may hold a quoted line break.
    let header = ''
    const bodies = new Set<string>()
    for (const survey of surveys) {
      const text = decoder.decode(files[`${survey.folder}/${valueLabelsName(Boolean(prefix))}`]).replace(/^﻿/, '')
      const end = text.indexOf('\r\n')
      header = text.slice(0, end)
      if (text.length > end + 2) bodies.add(text.slice(end + 2))
    }
    output[`${folder}/${valueLabelsName(Boolean(prefix))}`] = encode(`﻿${header}\r\n${[...bodies].join('')}`)
  }
  const dataBytes = [...groups.values()].reduce((total, { path }) => total + output[path].byteLength, 0)
  return {
    files: output, dataBytes, fileCount: groups.size,
    manifest: { ...manifest, layout: 'combined-by-generation' as const, files: combinedFiles,
      surveys: manifest.surveys.map((survey) => ({ ...survey, folder: `${prefix}${survey.generation}` })) },
  }
}

export interface MicrodataPart {
  partNumber: number
  fileName: string
  blob: Blob
  recordCount: number
  fileCount: number
  uncompressedBytes: number
  surveyKeys: string[]
}

/** Completed ZIPs also consume memory. This is separate from the CSV part budget. */
export const MICRODATA_RETAINED_ZIP_LIMIT = 40_000_000

/** Read each survey once; publish only complete whole-survey parts. */
export async function buildMicrodataParts(options: MicrodataBundleOptions & {
  onPart: (part: MicrodataPart) => void
  retainedZipLimit?: number
}) {
  const preflight = await preflightMicrodataPackage({ ...options, splitParts: true, estimateSize: false })
  const now = options.now?.() || new Date()
  let pending: Record<string, Uint8Array> = {}
  let manifests: PackageManifest[] = []
  const layout = options.layout || 'per-survey'
  let bytes = 0
  let records = 0
  let tables = 0
  let retained = 0
  let partNumber = 0
  const encode = (text: string) => new TextEncoder().encode(text)

  const completedKeys = new Set<string>()

  async function flush(final = false) {
    if (!manifests.length) return
    assertLive(options.signal)
    const singlePackage = final && partNumber === 0
    let merged: PackageManifest = { ...JSON.parse(new TextDecoder().decode(pending['manifest.json'])),
      part_number: partNumber + 1,
      surveys: manifests.flatMap((entry) => entry.surveys),
      files: manifests.flatMap((entry) => entry.files),
      value_labels: manifests.flatMap((entry) => entry.value_labels),
    }
    let fileCount = merged.files.length
    if (layout === 'combined-by-generation') {
      const combined = combineByGeneration(pending, merged)
      pending = combined.files; merged = combined.manifest; bytes = combined.dataBytes; fileCount = combined.fileCount
    }
    pending['manifest.json'] = encode(`${JSON.stringify(merged, null, 2)}\n`)
    pending['README.txt'] = encode(readmeText({ now, surveyCount: merged.surveys.length, fileCount, recordCount: records, testData: options.surveys[0].testData, values: options.values || 'codes', valueLabels: merged.value_labels, layout, partNumber: singlePackage ? undefined : partNumber + 1 }))
    options.onProgress?.({ stage: 'compressing', completed: partNumber, total: 1, label: `Part ${partNumber + 1}` })
    const archive = await (options.zip || compressInWorker)(pending, options.signal)
    assertLive(options.signal)
    if (retained + archive.byteLength > (options.retainedZipLimit ?? MICRODATA_RETAINED_ZIP_LIMIT)) {
      const remaining = options.surveys.filter((survey) => !completedKeys.has(survey.key))
        .map((survey) => `${survey.countryName} round ${survey.round} (${GENERATIONS[survey.generation].label})`).join('; ')
      throw new Error(`Prepared ZIPs reached the memory limit. Not prepared: ${remaining}. Download the completed parts, clear them, then select these surveys again.`)
    }
    retained += archive.byteLength
    partNumber += 1
    options.onPart({ partNumber,
      fileName: `${options.surveys[0].testData ? 'TEST_DATA_' : ''}DIEM_microdata_${isoDate(now)}${singlePackage ? '' : `_part${partNumber}`}.zip`,
      blob: new Blob([archive as BlobPart], { type: 'application/zip' }),
      recordCount: records, fileCount, uncompressedBytes: bytes,
      surveyKeys: merged.surveys.map((survey) => survey.key),
    })
    merged.surveys.forEach((survey) => completedKeys.add(survey.key))
    pending = {}; manifests = []; bytes = 0; records = 0; tables = 0
  }

  for (const [index, survey] of options.surveys.entries()) {
    assertLive(options.signal)
    const entries = preflight.resolved.filter((entry) => entry.survey.key === survey.key)
    const count = entries.reduce((sum, entry) => sum + entry.count, 0)
    if (count > options.budget.records || entries.length > options.budget.sourceTables) {
      throw new Error(`${survey.countryName} round ${survey.round} alone exceeds a part's record or table limit. No partial survey is offered.`)
    }
    if (records + count > options.budget.records || tables + entries.length > options.budget.sourceTables) await flush()
    let surveyFiles: Record<string, Uint8Array> = {}
    try {
      // Each survey is built as its own folder; a combined layout is applied per part in flush().
      await buildMicrodataBundle({ ...options, surveys: [survey], layout: 'per-survey', splitParts: false, estimateSize: false,
        now: () => now,
        // Flush before accumulating a survey beyond remaining CSV capacity. The
        // current survey's bounded chunks stay live and its rows are never reread.
        onEncodedBytes: async (surveyBytes) => { if (bytes + surveyBytes > options.budget.uncompressedBytes) await flush() },
        onProgress: (progress) => options.onProgress?.({ ...progress, completed: index, total: options.surveys.length,
          label: `${survey.countryName} round ${survey.round}` }),
        zip: async (files) => { surveyFiles = files; return new Uint8Array() },
      })
    } catch (error) {
      throw new Error(`${survey.countryName} round ${survey.round}: ${error instanceof Error ? error.message : 'Preparation failed.'}`)
    }
    const manifest = JSON.parse(new TextDecoder().decode(surveyFiles['manifest.json']))
    const surveyBytes = (manifest.files as DataFileManifest[]).reduce((sum, file) => sum + surveyFiles[file.path].byteLength, 0)
    const surveyRecords = manifest.files.filter((file: DataFileManifest) => file.values !== 'labelled' || options.values === 'labels')
      .reduce((sum: number, file: DataFileManifest) => sum + file.record_count, 0)
    if (surveyRecords !== count) throw new Error(`${survey.countryName} round ${survey.round} changed since the selection check. Prepare the selection again.`)
    if (bytes + surveyBytes > options.budget.uncompressedBytes || records + surveyRecords > options.budget.records) await flush()
    Object.assign(pending, surveyFiles)
    manifests.push(manifest)
    bytes += surveyBytes
    records += surveyRecords
    tables += entries.length
  }
  await flush(true)
  return { partCount: partNumber, recordCount: preflight.recordCount }
}

/** Revalidates, counts, downloads and compresses atomically. No partial package is returned. */
export async function buildMicrodataBundle(options: MicrodataBundleOptions) {
  const { surveys, requester, budget, signal, onProgress } = options
  const { resolved, recordCount } = await preflightMicrodataPackage(options)
  const values = options.values || 'codes'

  const now = options.now?.() || new Date()
  const files: Record<string, Uint8Array> = {}
  const manifestFiles: DataFileManifest[] = []
  const valueLabels: ValueLabelManifest[] = []
  const labelSources = new Map<string, ValueLabelSource[]>()
  const encode = (value: string) => new TextEncoder().encode(value)
  let uncompressedBytes = 0
  for (const [index, entry] of resolved.entries()) {
    assertLive(signal)
    const { survey, component, definition, where, countryField, roundField, count, labels } = entry
    const columns = usableFields(definition.layer.fields).map((field) => field.name)
    const plan: LabelPlan = labelPlan(definition.layer.fields, columns)
    const unlabelled: Record<string, UnlabelledCodes> = {}
    const labelTransform: RowTransform = (attributes) => labelRow(attributes, plan, unlabelled)
    const outputs: Array<'coded' | 'labelled'> = values === 'codes' ? ['coded'] : values === 'labels' ? ['labelled'] : ['coded', 'labelled']
    const { csvs, rowCount } = await fetchBoundedCsv(definition, where, columns, count,
      requester, budget.uncompressedBytes - uncompressedBytes, signal,
      outputs.map((kind) => (kind === 'labelled' ? labelTransform : undefined)),
      options.onEncodedBytes ? (bytes) => options.onEncodedBytes!(uncompressedBytes + bytes) : undefined)
    const finalCount = await requester<{ count?: number }>(`${definition.layerUrl}/query`, {
      where, returnCountOnly: 'true', returnGeometry: 'false',
    }, { signal })
    if (rowCount !== count || (finalCount.count || 0) !== count) {
      throw new Error(`${survey.countryName} round ${survey.round} changed while downloading. No partial package was created.`)
    }
    const folder = surveyFolder(survey)
    const stem = `${folder}_household${survey.generation === 'v3' ? `_${component.component}` : ''}`
    for (const [outputIndex, kind] of outputs.entries()) {
      const csv = csvs[outputIndex]
      const path = `${folder}/data/${stem}${kind === 'labelled' ? '_labelled' : ''}.csv`
      uncompressedBytes += csv.byteLength
      if (uncompressedBytes > budget.uncompressedBytes) throw new Error(MEMORY_BUDGET_ERROR)
      files[path] = csv
      manifestFiles.push({
        path, survey_key: survey.key, generation: survey.generation,
        component: component.component, authorizing_source: component.source,
        item_id: component.itemId, layer_id: definition.layer.id,
        layer_name: definition.layer.name,
        country_field: countryField, round_field: roundField,
        item_modified: definition.resource.item?.modified ? new Date(definition.resource.item.modified).toISOString() : undefined,
        query_endpoint: `${definition.layerUrl}/query`,
        query_parameters: { where, outFields: '*', returnGeometry: 'false', f: 'json' },
        record_count: count, test_data: survey.testData, values: kind,
        ...(kind === 'labelled' ? {
          label_source: 'arcgis_domains' as const,
          labelled_fields: plan.labelled.map(({ field }) => field),
          fields_without_domain: plan.fieldsWithoutDomain,
          ambiguous_domains: plan.ambiguousDomains,
          unlabelled_codes: unlabelled,
        } : {}),
      })
    }
    valueLabels.push({
      survey_key: survey.key, component: component.component, item_id: component.itemId,
      ...(labels.verified
        ? { status: 'verified' as const, basis: labels.audit.basis, audited_at: labels.audit.audited_at }
        : { status: 'unverified' as const, reason: labels.reason }),
    })
    if (labels.verified) {
      const sources = labelSources.get(survey.key) || []
      sources.push({ component: component.component, itemId: component.itemId, layerId: definition.layer.id, plan })
      labelSources.set(survey.key, sources)
    }
    onProgress?.({ stage: 'downloading', completed: index + 1, total: resolved.length,
      label: `${survey.countryName} round ${survey.round} · ${component.component}` })
  }

  for (const survey of surveys) {
    const folder = surveyFolder(survey)
    const included = [...new Set(manifestFiles.filter((file) => file.survey_key === survey.key).map((file) => file.component))]
    files[`${folder}/survey.txt`] = encode(`${survey.countryName} (${survey.adm0Iso3}), round ${survey.round}\nQuestionnaire: ${GENERATIONS[survey.generation].label}\n${survey.testData ? 'TEST DATA — simulated records, not survey results.\n' : ''}`)
    files[`${folder}/documentation_and_metadata.txt`] = encode(documentationText(survey, included))
    files[`${folder}/${valueLabelsName(survey.testData)}`] = encode(valueLabelsCsv(labelSources.get(survey.key) || []))
  }
  const layout = options.layout || 'per-survey'
  let manifest: PackageManifest = {
    package_schema_version: 3, kind: 'household-microdata', generated: now.toISOString(),
    hub: HUB_ORIGIN, test_data: surveys[0].testData, values, layout: 'per-survey',
    csv_text_neutralisation: CSV_TEXT_NEUTRALISATION,
    surveys: surveys.map((survey) => ({ key: survey.key, country: survey.countryName,
      adm0_iso3: survey.adm0Iso3, round: survey.round, generation: survey.generation,
      folder: surveyFolder(survey) })),
    files: manifestFiles,
    value_labels: valueLabels,
  }
  let packaged = files
  let fileCount = manifestFiles.length
  if (layout === 'combined-by-generation') {
    const combined = combineByGeneration(files, manifest)
    packaged = combined.files; manifest = combined.manifest; fileCount = combined.fileCount; uncompressedBytes = combined.dataBytes
  }
  packaged['manifest.json'] = encode(`${JSON.stringify(manifest, null, 2)}\n`)
  packaged['LICENCE.txt'] = encode(microdataLicenceText())
  packaged['README.txt'] = encode(readmeText({ now, surveyCount: surveys.length, fileCount, recordCount, testData: surveys[0].testData, values, valueLabels, layout }))

  assertLive(signal)
  onProgress?.({ stage: 'compressing', completed: 0, total: 1 })
  const archive = await (options.zip || compressInWorker)(packaged, signal)
  assertLive(signal)
  onProgress?.({ stage: 'ready', completed: 1, total: 1 })
  const fileName = `${surveys[0].testData ? 'TEST_DATA_' : ''}DIEM_microdata_${isoDate(now)}.zip`
  return {
    fileName, blob: new Blob([archive as BlobPart], { type: 'application/zip' }),
    fileCount, recordCount, uncompressedBytes,
  }
}
