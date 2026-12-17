# Changelog

## 2026-12-17 - Labelled V3 microdata downloads

- The label audit now covers the final V3 core and optional tables
  (`domains_authoritative`, V3 codebook recorded). Live run: 4 of 4 components
  passed (V1 251, V2 291, V3 mandatory 297, V3 optional 467 coded fields; V1/V2
  digests unchanged), and every readable grant copy matched its table, including
  the YEM 32 V3 copies. Labels and Both are offered for released V3 surveys.
- Early V3 test data stays coded-only, in the picker and the bundle.
- Released V3 packages note that ArcGIS cuts labels at 255 characters and the
  V3 codebook has the full wording.

## 2026-12-17 - V3 microdata grants listed as released surveys

- A V3 grant copied from the final V3 tables is now a selectable released
  survey on `/data/surveys?type=microdata`. Before, every V3 grant was treated
  as test data because the generation's master sources (the early V3 test
  services) are `preview`, so it only appeared in the "could not be matched"
  list. Test data is now decided per copy from its source tag
  (`isTestGrantView`); early V3 test copies stay test data.
- Grant bundles of early V3 test copies carry no final V3 documentation.
- With active grants but no confirmed survey, the picker no longer says the
  access has expired.

## 2026-12-16 - V3 microdata field descriptions and codebook

- `DOCUMENTATION_RESOURCES` lists the public V3 field descriptions
  (`b5433489f8464f5daa17edbf2bb37b6f`, aggregated data and microdata) and V3
  microdata codebook (`309293fc579c4dc3b05493b7d2cfd9d3`), both linked through
  their Hub `/catalog/` pages.
- Test data links no documentation: the V3 test sources are the early V3 test
  deployment (`e3`, COD round 12), which the V3 documents do not describe. Its
  packages and the picker say so instead. V3 packages show the new links once
  the V3 sources stop being `preview`.

## 2026-12-14 - Community subscriber register and inactive-account cleanup

- New `diem-community-cleanup` skill with `scripts/community_register.py` and
  `scripts/community_cleanup.py`: every Community account ever observed is kept
  in a private register on OneDrive (never Git) before any deletion. `plan`
  writes `review.xlsx` (with `owns` and `fao_email` flags); after the
  operator's yes, `apply` deletes the hash-checked list in batches of up to 200,
  each next batch confirmed by the operator. Content and groups of deleted
  owners are deleted permanently.
- First cleanup (31 / 12 months): 724 accounts deleted, Community 2,654 -> 1,930.
- Historical user lists from `AGOL_mgmt` imported (2,706 accounts, 72 recorded
  deletions). The old deletion scripts there are retired.
- `scan` reports how many accounts each pair of thresholds would remove; every
  scan, plan, deletion intent and result is logged (counts only) in
  `diem-survey-operations/community_cleanup/events.jsonl`. The community
  management notebook is unchanged. Authority: docs/community_cleanup.md.

## 2026-11-25 - Per-page link previews

- Links pasted into Teams, Outlook, Slack or LinkedIn now preview the page they
  point to (title, description, image) instead of the generic homepage card.
  A new `linkPreview` Firebase Function serves `index.html` with route-specific
  head tags for fixed pages, catalogue products and country pages; the
  deployment `firebase.json` written by `scripts/sync-web-repository.ps1` routes
  extensionless page paths to it.
- Previews carry a section photo (the page hero where one exists), a
  country photo for countries that have one, and Household Survey Explorer
  links name the country, round and theme from the URL. Photos are served
  from public/link-previews/ at fixed URLs.

## 2026-11-20 - Photo galleries in the catalogue and homepage

- Published photo-gallery rows join the DIEM catalogue (product type Photo gallery, search, filters, counts) and the homepage product set; wrappers mapped through `legacy_item_id` are hidden. Galleries with a recorded first publication date (`published_on`) enter Latest evidence. New catalogue fields `survey_keys` and `published_on`. Authority: docs/architecture.md and docs/editor_guide_current.md section 6.

## 2026-11-20 - Photo-gallery operator workflow

- Documented catalogue maintenance through management-group shared update, without enabling public service editing; corrected the deployed single-country limit and gallery placement/cache guidance. Authority: docs/editor_guide_current.md section 6 and docs/services_and_data.md.

## 2026-11-11 - Suggestions while typing country aliases

- Homepage and country directory search now match prefixes of alternate country
  names. Homepage country suggestions show the matched alias in parentheses.

## 2026-11-11 - Country search aliases

- Homepage country suggestions and the country directory now recognize alternate
  names and acronyms such as DRC, RDC, CAR and RCA for existing country pages.

## 2026-11-10 - Country page filters merged into one section

- Country pages now have a single **Find country evidence** section: product-type
  tiles, then search, an **Evidence pathway** select, year and sort. The
  separate "Choose a product" section and its row of pathway tiles were removed.
- Tile and option counts now reflect the search and the other active filters
  (`src/lib/countryFacets.ts`); choices that would give no results are disabled
  instead of leading to an empty list (e.g. Questionnaires under Hazard impact
  on `/countries/afg`).
- "No pathway assigned" is no longer offered on country pages; links carrying it
  (or `No pillar assigned`) are named and dropped. `/catalog` is unchanged.
- Product tiles stay in two columns down to 320 px. A tile click scrolls to the
  results only when they are off screen.
- Added `src/lib/countryFacets.test.ts` and `src/pages/CountryDetail.test.tsx`.
  Not yet deployed.

## 2026-11-06 - Afghanistan fertilizer report featured

- Replaced the StoryMap in the second **In evidence** slot on the Afghanistan
  country page with the fertilizer price assessment. Published through the
  ArcGIS country editorial table.

## 2026-10-29 - VISTA links moved to the official VISTA website

- The flood analysis VISTA cards now link the official VISTA website
  (`https://diem-vista.web.app/`), the Earth Engine asset preview
  (`https://fao-oer.projects.earthengine.app/view/vista-preview`) and the user
  guide (`https://diem-vista.web.app/user_guide.html`). The comparison-explorer
  and bucket-browser cards were replaced; both remain reachable from the VISTA
  website. No Hub page links `diem.fao.org` any more, and the VISTA
  architecture diagram names the new host. Not yet deployed.
- The VISTA section now explains the atlas in the VISTA website's terms: a
  plain-language lead ("is this flood normal for the time of year?"), the two
  questions VISTA answers, a key-facts row, a static four-step method strip
  (gather, summarise, set a threshold, apply), three cards for the count,
  frequency and dominant-class baselines linked to their user-guide anchors,
  and a short limits note.
- Corrected the EVE description: EVE uses VISTA's rolling monthly
  flood-frequency baseline with a configured 25% seasonal cutoff, which is
  EVE's rule rather than a universal VISTA classification. The page previously
  said EVE compares each observed dekad.

## 2026-10-28 - Combined microdata packages by questionnaire version

- The microdata Options step offers "Combine surveys by questionnaire version"
  when two or more surveys are selected. Each generation folder (`v2/`, `v3/`)
  then holds one CSV per table and values choice, with the rows of every survey
  in that download part stacked under a single header, plus `surveys.csv`
  (`TEST_DATA_surveys.csv` in test mode; in both layouts test packages now also
  name the mapping `TEST_DATA_value_labels.csv`),
  one `documentation_and_metadata.txt` and a deduplicated `value_labels.csv`.
  V2 and V3 are never combined; tables whose columns differ (for example a
  grant view with fewer fields) go to a numbered `_columnsN` file instead of
  being reshaped. Combining happens within each whole-survey part.
- The microdata manifest is now `package_schema_version: 3`: a top-level
  `layout`, and `country_field`/`round_field` on every file entry. In the
  combined layout, each survey slice keeps its own entry pointing at the shared
  file. Separate survey folders remain the default. This reverses the earlier
  "no combined layout" decision at the owner's request. Not yet deployed.

## 2026-10-28 - Boundary explorer downloads

- The administrative reference boundary explorer asks for a country, not a
  survey round, and its script examples no longer mention rounds. Survey
  datasets keep the country-and-round guidance and round examples.
- Before a whole-layer Shapefile or KML export of the boundaries, the explorer
  says to filter to one country first, until a country code, country name or
  pcode filter limits it to one country (a name like adm1_name can span
  countries). A failed export names selection size as a likely cause, not a
  confirmed one: the signed-in failure was not reproduced.
- Boundary Python and R scripts now download geometry (GeoJSON, GeoPackage,
  shapefile) without sign-in. Both were generated from the app code and run
  against the current and archived services. Python is verified on the whole
  ADM2 layer; R is not: one heavy batch is not served within 10 minutes.
- This entry and the two below (simpler workspace reference panel, microdata
  explore links) plus the guide consolidation were deployed to review and
  production on 2026-10-28 from deployment commit `46c69f14` (Manual Deploy runs
  40723186100 and 40728173344).

## 2026-10-28 - Microdata explore links beside the surveys

- Remove "Access details and table exploration" from the microdata access
  summary; it repeated each grant's scope and export status and stayed visible
  on every step. The summary is now one status line with Re-check access.
- Explore-only survey rows link to their table(s), filtered to the survey's
  country and round; V3 rows name the mandatory and optional tables. Active
  grant tables that produced no confirmed row, matched per table, are listed
  beneath the survey list with their own Explore links, also when the whole
  inventory fails to load.

## 2026-10-28 - Simpler workspace reference panel

- The workspace's "Technical resources and source datasets" panel is now
  "Boundaries and documentation" and holds only those two lists, for both
  aggregated data and microdata. Removed the per-source status list, the
  test-data-mode button (Contributors still use `?test=1`), API and analysis
  tools, and the microdata panel's household collections and duplicate
  boundaries.
- The guide drops its Data API section and the pointer to opening source
  datasets directly, and describes the coded/labelled download choice instead
  of the labelling tools.

## 2026-10-28 - Data access guidance consolidated into the guide

- Retire the "How to access data" page: `/data` now redirects to `/data/guide`,
  keeping query string and fragment, so `/data#aggregated` and `/data#microdata`
  land on the matching guide sections. Header (desktop and mobile), footer, About,
  the workspace gate and the dataset explorer breadcrumb now point at Your
  surveys or the guide; the sitemap drops `/data`.
- The guide leads with three actions (choose and download surveys, FAM, request
  microdata access) and puts access, aggregated data and microdata before a
  shortened DIEM background, generations and reference sections. Generation
  cards now say "No production data yet" while a generation's aggregated
  services are all preview.
- Remove `DataAccess.tsx`, its test and the stylesheet rules only it used. Add
  `DataGuide.test.tsx`.

## 2026-10-22 - Guided survey data flow

- Turn `/data/surveys` into a step-by-step flow: an entry choice between
  aggregated data and household microdata, then one ordered step list with Back
  and Next (aggregated: Surveys, Options, Review, Download; microdata: Surveys,
  Options, Review, Licence, Download). Steps stay mounted, so selections, checks,
  licence acceptance and prepared parts survive navigation.
- Add the URL contract in `src/lib/surveyFlow.ts` (`type`, `step`, `surveys`,
  `country`, `round`), with step guards that return a skipped-ahead URL to the
  earliest unfinished step and survey requests applied only to surveys the
  account is offered, naming any that are not. Grant invitation hashes still
  open the microdata route.
- Review now counts records and checks access by itself, once per package
  configuration, with cancellation on leaving Review or changing the package and
  no automatic retry. The microdata check passes cancellation to source
  resolution and the survey register and reports sampling as its own phase;
  aggregated counts are cancellable and run at most six at a time.
- Country pages link to the flow with the country chosen ("Get aggregated data",
  "Access household microdata"); the surveys catalogue adds "Get data" per
  round. Clearer microdata access summary wording; an account without a
  microdata path is offered the catalogue and request form directly.
- Deployed to review and production on 2026-10-22 from deployment commit
  `c4aee1f` (Manual Deploy runs 39761775574 and 39762176331).

## 2026-10-22 - Architecture diagram review improvements

- Correct the Hub diagram's token persistence, shared microdata access paths and
  browser-first invitation checks. Make all four authoritative source diagrams
  standalone UTF-8 documents with explicit architecture status, reference dates
  and expandable numbered reading guides; distinguish VISTA's planned and
  conditional components. Reroute the master-access arrow so it crosses nothing.
- Use a native modal dialog for expanded diagrams and include complete handoff
  descriptions on phones. The Hub panel and the expanded dialog show each
  diagram's status, which the embedded document then omits; downloads keep it.
  Document the iframe Escape limitation and optional, backward-compatible
  manifest metadata in `docs/architecture_diagrams.md`.
- Deployed to review and production on 2026-10-22 from deployment commit
  `13e19bc` (Manual Deploy runs 39749860521 and 39750276270).

## 2026-10-21 - Contributor architecture page

- Add `/architecture`, `/architecture/:key` and `/architecture/:key/full`: a
  Contributor-only page with a "How DIEM works" hero, a manifest-driven system
  map, tabs, and the four architecture diagrams in sandboxed, sanitized iframes
  with expand, full-page and download actions. The link appears only in
  Contributor navigation. Diagram files are public by decision; the gate controls
  what the Hub shows and loads.
- Add `scripts/sync_architecture_diagrams.mjs` and its config to copy the
  diagrams from their repositories with commit, date and hash provenance.
- Fix the cross-diagram footers in all four source repositories (EVE linked
  `architecture.md` instead of the Hub diagram), committed there and re-synced.
- Deployed to review and production on 2026-10-21 from deployment commit
  `7449aed` (Manual Deploy runs 39666266138 and 39666705563).

## 2026-10-21 - Architecture diagram

- Add a conceptual Hub architecture diagram, `docs/diagrams/diem_hub_architecture.html`, that continues
  the monitoring-system diagram in `hh_survey_v3`; linked from `docs/architecture.md`.
- Link the Hub diagram and `docs/architecture.md` to the VISTA architecture diagram,
  `vista-water-atlas/docs/diagrams/vista_architecture.html`.

## 2026-10-21 - Survey catalogue cache freshness

- Add a shared five-minute `catalogWindow` URL parameter to every monitoring
  config-view query and homepage survey statistics request, limiting stale CDN
  reuse on fresh reads without changing visibility or polling open pages.
- Test stable window keys, exact rollover and every affected request path.

## 2026-10-20 - Community login report

- Add validated one-time Windows Credential Manager setup and noninteractive
  stored-credential login for fresh skill reports, without passwords in chat,
  command-line arguments or plaintext files.

- Add an internal read-only Python report for Community organization
  members, with optional legacy-group scope, cumulative login windows and
  exclusive inactivity bands. Export summary and per-user CSVs; keep unknown
  dates separate and never modify accounts.
- Add a launchable Jupyter notebook and masked username/password authentication
  against the Community portal, independent of Pro's FAO sign-in. Document
  execution and interpretation. The user verified the live report against
  2,565 members and completed secure credential setup.
- Fix a notebook `datetime` name collision after authentication with distinct
  date imports. Add a complete mocked report regression and show the local
  failing function/line in unexpected-error diagnostics.

## 2026-10-19 - Clickable card titles

- Card titles now open the card's destination on hazard impact assessment
  dossiers, country highlight cards and photo gallery cards, matching catalog
  and country resource cards. The title links share a `card-title-link` style
  and stay out of the tab order, so each card keeps a single keyboard stop.

## 2026-10-09 - Shorter popup dismissal

- Reduced the Featured update default dismissal period from seven to three days,
  including the legacy campaign fallback and newly provisioned campaign schema.
- Existing dismissal timestamps use the shorter default without clearing browser
  storage; explicit editor-configured `dismiss_days` values remain authoritative.
- Updated promotion and popup management documentation. Deployment is pending.

## 2026-10-06 - Microdata inventory loading and layout

- Make the download inventory the primary microdata view. Replace repeated grant cards with one access summary and a collapsed scope/export/explorer disclosure; show version-specific documentation in the inventory and for selected surveys. Keep collections and boundaries collapsed below the picker.
- Move grant discovery into a workspace hook, preserve the inventory during re-checks, start register/master work while grant discovery runs, confirm survey rows with at most six concurrent requests, and reuse item/service definitions within the current inventory run. Download preflight and preparation continue to re-resolve access.
- Deduplicate overlapping grant components even without master access, preferring an export-enabled source. Preserve invitation and legacy microdata anchors. Display existing survey-register collection dates when available.
- Verification: 125 relevant tests and production build pass. Live signed-in preview lists 208 surveys, retains the inventory during re-check, and confirms 6,275 records / four CSVs for Yemen V1 round 3 and V2 round 5 in Both mode. Desktop/mobile layouts checked. The existing incomplete-source warning persists; no before/after latency comparison or new full archive test is claimed.

## 2026-10-06 - Country map hover names

- Replace the map-wide “Countries covered by DIEM” hover title with each
  highlighted country's name. Preserve the map's accessible label, country-link
  labels and hover/focus information panel.

## 2026-10-05 - Whole-survey microdata download parts

- Review follow-up: when the complete selection fits one ZIP, restore automatic
  download with its ordinary filename and retain a fallback link. Multiple parts
  still require individual clicks. ZIP-retention failures name every survey not
  offered, and both builders share README generation including timestamp and
  licence wording. Cancel and progress text consistently say preparation.
- The four-survey Both-mode memory probe completed successfully. Sampled heap
  peaked at 125.53 MB; the 40 MB CSV cap is not a total-memory guarantee. Worker
  buffers are transferred, and the generated ZIPs totalled 3.42 MB. Low-memory
  device and worst-case coverage remain open.

- Prepare selected surveys once, splitting by actual encoded CSV bytes,
  records and source-table limits into whole-survey ZIP parts. Each part has
  its own licence, README, manifest and survey documentation. A single survey
  that exceeds a part limit still fails explicitly.
- Offer a separate download link for each finished part instead of starting
  multiple automatic downloads. Cancellation or later failure preserves finished
  parts. Errors receive focus and replace the misleading ready hint.
- Access checking shows an informational size estimate from a small sample
  encoded with the selected coded/labelled mode. It does not reject selections.
  Prepared ZIP retention is capped separately at 40 MB, with explicit cleanup.

## 2026-10-05 - Release-filtered temporary microdata copies

- Infrastructure V1 (formerly Archived) and V2 grant copies now inherit the
  existing manifest's release-filtered status through strictly checked copy
  provenance. This fixes the missing-`opendata` block in the explorer, survey
  picker and package builder. Unknown provenance still fails closed, a present
  release field retains priority, and export re-resolves the grant.
- Regression tests cover both sources, malformed provenance, selection,
  package preflight and removal of provenance before download. Production
  verification requires deployment and a signed-in test-recipient pass.
- Review cleanup: named provenance tag constants, defensively normalized tags,
  clarified copy metadata documentation and excluded stale Claude worktree
  suites from Vitest without removing its standard exclusions.

## 2026-10-02 - Upload dates in search suggestions

- Homepage and catalogue search product suggestions now show “Added Month Year”
  in English, using the linked primary item's ArcGIS `created` timestamp (the
  upload-date proxy, not a verified publication date). Missing or invalid dates
  are omitted. Product metadata sits below the title in narrow dropdowns.

## 2026-10-01 - Clearer microdata download instructions

- Reduced the microdata page's initial reading load with expandable access
  routes, questionnaire documentation and ArcGIS source names. Added numbered
  selection, file review and licence/download steps and a questionnaire-version
  callout. A single available country opens automatically.

- Renamed the picker to Download microdata and explained questionnaire versions,
  file structures and matching documentation. The ten-survey cap is mentioned
  only when a user attempts to exceed it.
- Show a no-access or expired-access sentence after a successful empty access
  check. Accepting the microdata licence keeps its disclosure open.

## 2026-10-01 - Temporary microdata invitations and copy grants

- Private grant invitations now read the recipient's own invitation-detail
  response before trying the group endpoint or registry backend. ArcGIS embeds
  the group's tags there, allowing direct Hub acceptance before membership;
  mismatched invitation, group or recipient responses are refused.

- Corrected the ArcGIS invitation fallback to the Groups page; the old
  notifications.html destination does not exist. In-Hub acceptance remains
  available for confirmed grant invitations.
- Read metadata schemas 1 (legacy views) and 2 (operator-owned filtered copies),
  retaining per-item ArcGIS authorization and strict scope validation. Schema-2
  copies were previously discarded after successful group acceptance.
- Corrected V3 join instructions and bundle keys to
  `adm0_iso3 + round + survey_id`; `hh_id` is a panel identifier.


## 2026-10-01 - Product descriptions use source text only

- Product pages omit the summary when ArcGIS has no snippet instead of adding
  generic publication text. Search and social descriptions are also left empty
  for these products, without substituting the site's general description.

## 2026-09-30 - Survey catalogue opens the Explorer landing page

- Published survey rounds now link directly to `/monitoring` with country,
  round and `landing=1`, bypassing the Hub's thematic-area chooser. The
  Household Survey Explorer handles thematic-area selection for that survey.
- Kept the Explore link styling and updated the discovery documentation.

## 2026-09-30 - Card titles lead; headings no longer light

- Catalogue, homepage and country cards now put the title first, set in the
  semibold heading weight, followed by one sentence-case line such as
  "PDF · Added 31 August 2026". The pathway tag and the "Available in" row stay,
  quieter; a single edition is plain text rather than a chip.
- A record with no product type no longer shows a "Type not recorded" badge on
  its image.
- `h1`-`h4` now default to weight 600 instead of the FAO theme's 300, which
  left card and section titles fainter than the metadata about them. The
  product-page title is smaller and less tightly tracked to suit the weight.

## 2026-09-30 - Product pages read only their own family and monitoring link

- A product page no longer loads the whole content group to list its language
  editions. A narrow group search, `id:<family> OR tags:"diem-family:<family>"`,
  returns the family, reading additional pages only if ArcGIS paginates it;
  siblings pass the catalogue's visibility and
  `Discoverable product` gates. Checked live against all 40 multi-edition
  families and 40 single-edition products: identical results.
- The monitoring-round check no longer reads the whole survey schedule. The
  service returns only rows whose product links mention the item id, which then
  pass the same normalization; agreed with the full scan on 40 linked items.
- In the measured sample, a cold product visit drops from about 2.2 MB in 11
  requests to under 10 kB in two, beside the unchanged live membership check.
  Either lookup failing leaves
  the page as one edition with the ordinary citation.

## 2026-09-30 - Approved performance and mobile UX fixes

- Contain the country round table's screen-reader text within its own horizontal
  scroller, removing Niger's document-wide overflow at narrow widths.
- Let the mobile catalogue hero end near its content instead of inheriting the
  later 440 px desktop minimum. The first card moves about 173 px higher at a
  roughly 375 px CSS viewport; the pathway control is unchanged.
- Give generated, hashed `/assets/**` files one-year immutable caching in the
  Firebase configuration template. This takes effect only after a separately
  authorized web-repository synchronization and deployment.
- Bound homepage hero slides to active, outgoing and next images, and stop
  rotation and preloading while the hero or tab is out of view. The outgoing
  image keeps its pan position through the reveal, and stable DOM ordering
  avoids a transition jump. The user chose to remove the pause button;
  reduced-motion readers keep one still image.
- Expire the in-memory country catalogue after its 15-minute TTL so the next
  load rechecks ArcGIS group membership. Already-open pages retain their current
  settled view. A failed refresh remains retryable.

## 2026-09-25 - Microdata download step with licence acknowledgement

- The microdata package download now follows the package review directly, in
  a "Download" step with a three-item progress checklist (select, check
  access, accept licence). The full licence is in a collapsible panel; the
  download button is always visible but stays disabled, with a hint saying
  what is missing, until access is checked and the licence is accepted.
- The hint now explains checks in progress and failed checks. Acceptance clears
  on an account switch, and closing the licence after acceptance moves keyboard
  focus to the download button when it is ready. The phone-size licence row
  gives its text room to wrap and places Review beneath it.

## 2026-09-25 - Labelled values enabled for V1 and V2 microdata

- ArcGIS coded-value domains are now the authoritative microdata labels. The
  audit gained `--domains-authoritative`, which reports codebook differences as
  warnings; V1 and V2 household tables passed and are recorded in
  `src/data/auditedDomains.json`, so the picker offers Labels and Both for them.
  V3 tables still have no domains and stay coded.

## 2026-09-25 - Neutralise spreadsheet formulas in CSV exports

- All CSV exports now prefix `'` to text values that start with `=`, `+`, `-`, `@`, tab or carriage return, so spreadsheets do not run them as formulas. Numeric values, including negative codes such as `-99`, are unchanged. Aggregated survey and household microdata packages record the rule in README.txt and manifest.json.
- CSV fields containing a bare carriage return are now quoted.

## 2026-09-25 - Labelled microdata values

- The microdata package picker offers coded values (default), labels, or both.
  Labelled CSVs replace codes with coded-value domain labels in the same columns
  and rows; unknown codes stay raw and are reported in `manifest.json`
  (`package_schema_version` 2). Every survey folder gains `value_labels.csv`.
- Labels are gated by a new read-only audit, `scripts/audit_microdata_domains.py`,
  which compares domains with the V1/V2 codebooks and records per-field domain
  digests in `src/data/auditedDomains.json`. Preflight refuses labels when the
  live schema or a grant view no longer matches. The first audit found codebook
  differences in V1/V2 and no domains in V3, so labels remain unavailable until
  the domains are fixed and the audit is recorded.
- The package budget now limits source tables (20) separately from the CSV
  files written, and counts coded and labelled bytes together.

## 2026-09-24 - Recover from stale route bundles after deployment

- Refresh once when a previously open Hub tab cannot load a lazy route chunk after a new deployment. If loading still fails, show a retry control instead of a blank page.
- Have Firebase revalidate HTML route responses, including SPA fallback routes, so a refresh picks up the current bundle while fingerprinted assets retain their normal caching.

## 2026-09-24 - Restore Hub traffic measurement

- Added the existing DIEM Hub GA4 web-stream tag (`G-LPWNHSGJC5`) to the Vite entry page. The GA4 web stream should have enhanced measurement page views for browser history changes enabled to count in-app route navigation.

## 2026-09-24 - Clarified catalogue citation languages

- Products linked from published monitoring survey rounds now show the three-language DIEM-Monitoring data citation from the guide alongside their publication citation. The publication citation retains its published title; its language controls appear only for living products. Both references can be copied separately.

## 2026-09-23 - Plain-language source and access copy

- Removed platform names from Hub-authored page copy, product actions, loading
  and error messages, API guidance, and microdata invitation prompts. Product
  identifiers and source links remain available where useful, but are labelled
  in terms of what readers can do with them.
- Removed the catalogue's platform-group shortcut. The required Esri basemap
  attribution remains on maps that use that provider's tiles.

## 2026-09-23 - Microdata survey loading feedback

- The microdata tab now displays a prominent, accessible loading message while
  the account's household datasets and survey-round statistics are checked.
  It disappears when discovery completes and does not suggest an empty list
  while the check is still running.

## 2026-09-23 - The Hub serves the production domain

- `HUB_ORIGIN` is `https://data-in-emergencies.fao.org`. Every absolute Hub link
  moves with it: package files, citations, and the documentation and boundary
  links in `protectedData.ts`. Canonical URLs and structured data already named
  this address.
- Removed the legacy `/maps/<id>` links from the microdata and aggregated
  resources. They named a path the previous site served and the Hub does not, so
  on the production origin `hubPath` would have read them as in-app routes and
  sent a reader to the 404 page. The entries now follow the V3 convention of
  carrying no `href`, and open their ArcGIS item page.
- Packaged dataset exports call ArcGIS's own
  `hub.arcgis.com/api/download/v1/items` rather than the same path on the Hub's
  domain, which the previous site proxied. It is the same generator, sharing the
  same export jobs and the same v1 contract, so the download flow is unchanged.
  Hub-owned generation remains Phase 2 work.
- The data access guide links the Hub's own catalogue, filtered to
  questionnaires, in place of the previous site's `/search` tag query.
- The country brief link is built from `HUB_ORIGIN`; the Hub routes
  `/datasets/:datasetId/explore` itself.
- Addresses the previous site served on this domain - `/documents/<id>/about`,
  `/maps/<id>`, `/apps/<id>/explore`, and the `org::title` slug form - now open
  the same product in this catalogue instead of the 404 page. A slug is resolved
  through ArcGIS's own Hub API, which outlives the previous site. This matters
  beyond bookmarks and published reports: 39 such links are written into the
  country page introductions in the editorial table, and all 39 resolve to a
  published product. `/search` opens the catalogue.
- Added `public/torii-provider-arcgis/hub-redirect.html`, a static page at the
  address the account-creation link registers as its OAuth redirect. The
  previous site served it; without it a reader who had just created an account
  would land on the Hub's 404 page. It completes no sign-in - the credential
  belongs to the account-creation application, not to the Hub's OAuth client -
  and drops the fragment that carries it.

## 2026-09-23 - Microdata package groundwork and survey picker

- Added microdata-specific master and temporary-grant survey confirmation,
  applying the existing validated-survey and `opendata` gates to actual visible
  rows before treating grant scope as downloadable survey data.
- Added a separate transactional microdata archive-builder prototype with
  source revalidation, version-matched documentation links, separate V3 tables,
  and caller-supplied memory limits. It is not connected to a download control;
  realistic package sizes still require authenticated measurement.
- V3 component roles are manifest metadata rather than a hardcoded item ID.
  The workspace and archive now share one source for microdata licence terms.
  Grant discovery uses one-row probes, retains distinct failure causes and
  propagates cancellation; the builder encodes household CSVs in bounded pages.
- Signed-in schema checks found no exposed `opendata` field on the V1/V2 master
  items. Their creator confirmed that both are ArcGIS views already restricted
  to `opendata = 1`; the manifest now declares those two items release-filtered.
  Other unflagged microdata still fails closed for non-Contributors.
- The workspace now offers a country-grouped microdata survey picker, an
  account-scoped ten-survey selection, V3 mandatory/optional choice, and a live
  access-and-record-count preflight. It shares the temporary-grant discovery
  result with the existing grant list. Signed-in one-survey, V3 two-table, and
  ten-survey browser probes informed a 50,000-record / 40 MB encoded-CSV budget.
  The cancellable download is enabled after preflight, with the full microdata
  licence at the download point and no partial archive on failure.

## 2026-09-22 - Combined aggregated survey packages

- The survey workspace now offers a combined export layout for multiple surveys.
  Compatible surveys share one CSV per source and questionnaire generation;
  separate survey folders remain the default.
- Combined packages include a generation-level survey index and documentation,
  a versioned manifest with actual contribution counts, and the source queries.
  Preflight and build enforce output-file, source-slice and record limits, with
  an option to return to separate folders when a combined file exceeds 20,000 rows.

## 2026-09-22 - One survey rounds table on /monitoring-system

- The arrival and departure board and the product library below it listed the
  same country-rounds twice. Both are replaced by one light table: country,
  round, fieldwork, publication date, the round's products as links, and an
  Explore action that opens the thematic-area chooser.
- Search, status (shown only while upcoming rounds exist), year, product and
  language filters, and sorting by country, round or date. Filters are kept in
  the address, so a filtered view can be shared. 15 rows at a time; rows
  become cards on narrow screens.
- Only products a survey round links to are listed; catalog items no round
  points at (the former Contributor-only "Other resources") are dropped.
- If the Hub catalog request fails, rounds still load with their monitoring
  links and a retry notice.
- Page and sharing titles end in "| FAO"; the FAO emblem is the favicon.

## 2026-09-22 - UN boundaries on the dataset explorer maps

- `/data/:datasetId` maps now draw the FAO-customised ArcGIS vector style
  (item `58420c8cfe754b11ba4d9ecd07a62da0`) beneath the DIEM features, instead
  of the Esri Light Gray base and reference tiles, whose boundaries followed
  Esri's worldview. The background shows UN boundaries, including the Abyei
  area, and UN country names.
- MapLibre draws the style inside Leaflet, so features, popups, extent loading
  and the reset control are unchanged. It is loaded only when a map opens.
- Without the style or WebGL, the map falls back to the Hub's UN Geodata
  simplified geometry; the credit line follows whichever background is drawn.
- The map legend moved to the bottom-left corner, clear of the credit line and
  scale bar.
- Map review follow-up: boundary lines are a darker slate, legible on the blue
  covered fill; Jammu and Kashmir and Aksai Chin take the ordinary grey rather
  than white; both world maps stop at 4x, and the geometry is generalized for
  that zoom (57 KB compressed, down from 82 KB). The country-profile outline
  has a visible light outline and light UN lines, and adds a neutral area only
  when a disputed-type UN line separates it from the country, so Afghanistan
  no longer shows Jammu and Kashmir.
- Abyei is now drawn on the world maps and on the Sudan and South Sudan
  profile maps, from UN Geospatial's ClearMap service, as a neutral area with
  its dotted limits. The profile outline no longer draws over dashed or dotted
  UN lines, so South Sudan's northern boundary shows as dashed.
- Review follow-up: the dataset map now shows the full map disclaimer, which
  the UN basemap requires on any map that can show Israel; the shared
  disclaimer gains the UN's Falkland Islands (Malvinas) sentence on every map.
  The fallback also covers failures MapLibre reports after the style is
  attached: UN boundary tiles that never load, or a lost WebGL context.

## 2026-09-22 - UN boundaries on the Hub's world maps

- `/countries`, `/hazard-impact-assessments` and the country-profile outline
  now draw UN Geodata simplified instead of Natural Earth 110m, answering the
  communications review that disputed boundaries did not follow FAO.org
  practice. Somaliland, Kosovo and Northern Cyprus are no longer separate
  shapes; Jammu and Kashmir and Aksai Chin are neutral areas; boundaries are
  drawn as the UN's solid, dashed, dotted and dash-dot lines.
- Fills and lines come from one shared topology built by
  `npm run build:boundaries`, which fails on an unknown line type or on a
  boundary that leaves the area edges. Fill colours and line symbols are read
  from the UN attributes, not from a list in the code.
- Fills are outlined in their own colour, which closes the anti-aliasing seam
  that otherwise showed through dashed and dotted lines.
- `/countries` now zooms like the hazard map, through the shared
  `useMapZoom` hook and `MapZoomControls`.
- Tanzania is highlighted on the countries map again: the map no longer
  converts `TZA` to the retired `TZN` code.
- The map disclaimer credits United Nations Geospatial.
- `/countries` no longer widens to 873 px on phones. Screen-reader text in the
  coverage matrix is absolutely positioned and escaped the matrix's scroll
  clip, because the scroller was not its containing block; the scroller is now
  `position: relative`.

## 2026-09-21 - Community aggregate eligibility and provisioning state

- Every validated DIEM Community account now receives the `aggregatedData`
  capability. The FAO Community Members group is the cross-organization ArcGIS
  provisioning mechanism, not a separate entitlement.
- When every aggregate source returns 403, the workspace reports delayed
  ArcGIS authorization instead of the misleading "0 surveys available". The
  external repair remains adding the account to role 1 and running the
  community synchronization notebook.

## 2026-09-21 - Clearer paths into survey data

- The Household surveys menu now exposes the public data overview, **Your
  surveys**, and the data access guide on desktop and mobile. Exact current-page
  markers distinguish those related destinations for assistive technology and
  in the mobile menu. The footer mirrors the same destinations.
- Protected dataset explorers keep **Your surveys** in their breadcrumb trail,
  instead of returning an authenticated user only to the public overview.
- Contributor test-mode copy now says simulated surveys replace production
  surveys. The previous word "adds" contradicted the enforced separation.
- The signed-out `/data` hero links to the public guide instead of sending a
  visitor from one sign-in gate to the workspace's second sign-in gate.
- The local HTTP browser-test callback is documented as
  `http://127.0.0.1:4174/oauth-callback.html`; ArcGIS must register that exact
  redirect before authenticated browser testing can use it.

## 2026-09-21 - Reliable navigation to lazy-page anchors

- Hash links now wait for lazy route content to mount before scrolling. Links
  such as `/data#microdata` previously preserved the fragment but remained at
  the hero because the shared scroll effect ran while Suspense still showed its
  loading fallback.

## 2026-09-21 - Package links open on the review server; unlisted items open by direct link

- One constant, `HUB_ORIGIN` (`src/lib/hubOrigin.ts`), holds the Hub's own
  address for every absolute link: package files, citations, documentation and
  boundary links. It is the review server (`https://diem.review.fao.org`) until
  go-live; the switch and the remaining old-site addresses are listed in
  `docs/development_workflow.md`, "Going live".
- Field descriptions and both reference-boundary items now link to their Hub
  product page (`/catalog/<id>`) instead of the old site's `/documents` and
  `/maps` pages.
- A product page opens any public item in the content group at its direct
  address. The `Discoverable product` role now only decides what listings show,
  so unlisted items (field descriptions, boundaries) no longer read as withdrawn.

## 2026-09-21 - Wording: "How to access data", "Your surveys"

- `/data` is now titled **How to access data** (page title, header, footer,
  breadcrumbs): it holds instructions only.
- The phrase "survey (data) workspace" is gone from the guide and every page;
  the section is **Your surveys** everywhere. Buttons that opened it now read
  **See surveys available for download**.
- The generations heading on `/data` no longer says "chosen for you"; it
  presents one questionnaire refined over three generations.
- The guide's **How to cite** shows one citation at a time with English /
  Français / Español tabs and a copy button, in the body font, instead of three
  stacked serif boxes.

## 2026-09-21 - Validated gate in the explorer; clearer survey list and packages

- **Dataset explorer:** community members now see aggregated rows only from
  surveys the register marks Validated = Yes, as in the workspace, on top of
  `opendata = 1`. Nothing is queried until the register answers; if it cannot
  be read the explorer says so.
- **Package limit explained:** at 10 surveys, clicking another survey no longer
  does nothing. The row stays clickable and says, on the row, why it was not
  added and what to do.
- **Collection dates in the survey list,** from the survey register
  ("Mar 2024 – Apr 2024"), beside the round.
- **Generation badges link** to the data guide's explanation of the three
  questionnaire generations (`/data/guide#generations`).
- **Package documentation:** each survey folder carries
  `documentation_and_metadata.txt` with the links from the end of the
  workspace (generation, field descriptions and metadata, reference boundaries,
  API and analysis tools, source services, data guide). It replaces the
  `metadata/` folder's raw field lists and layer schemas. The tools list is now
  one shared constant (`ANALYSIS_TOOLS`).

## 2026-09-21 - Two-level visibility for community members

- **Fixed:** a DIEM community member was offered 0 aggregated surveys, because
  aggregated layers without an `opendata` field were withheld outright. They
  now fail open; unflagged microdata still fails closed.
- **Survey level:** non-Contributors are offered only surveys the survey register
  marks `round_validated = Yes` (`fetchValidatedSurveyKeys` in
  `monitoring.ts`). An unreadable register fails closed with a named message.
- **Feature level:** within those surveys, `opendata = 1` still filters rows for
  non-Contributors, in discovery, counts, extracts and the dataset explorer.
- Contributors see every survey and every row, as before.

## 2026-09-21 - The visibility rule governs survey data only

- The explorer applied the fail-closed rule to every dataset it opens, so
  administrative boundaries and public catalogue datasets - which carry no
  `opendata` flag and are not survey data - were withheld from every
  non-Contributor. The rule now applies only to aggregated data and household
  microdata, grant views included (`governedByVisibility`).
- A withheld dataset no longer sends its filter-option query either.
- `src/pages/DatasetExplorer.test.tsx` is new: the explorer had no tests, and both
  defects lived in it.

## 2026-09-21 - Fail closed on unflagged layers; scope the filter-option cache

- A layer with no `opendata` field is now withheld from non-Contributors instead
  of being shown unfiltered: without the flag no row is marked released.
  Discovery marks the source `withheld` without querying it, and does not count
  it against the viewer's total; the dataset explorer says the dataset has not
  been released and sends no queries, rather than presenting "0 records".
- The explorer's filter-option cache is keyed by visibility scope as well as by
  field, so a round list read for a Contributor - unreleased rounds included -
  is never offered to the same page viewed as a non-Contributor.

## 2026-09-21 - Released-data visibility, grouped survey list, readable dark headings

- **Only released data for non-Contributors.** Survey discovery, every package
  count and extract, and the dataset explorer now show a non-Contributor only
  rows with `opendata = 1`; Contributors see unreleased rows too
  (`src/services/visibility.ts`). **Correction:** this entry first said it mirrors
  the dashboard "so the two cannot disagree". That was false: the dashboard's
  filter is switched off today (`enforceOpendata: false`), and it fails open on a
  layer without the field where the Hub now fails closed. The differences are
  set out in `docs/data_access.md`, "Content visibility". It is presentation,
  not security — see `docs/data_access.md`, "Content visibility". Test-data mode
  is now Contributor-only, since every test survey is `opendata = 0`.
- **Survey list grouped by country.** The picker shows one collapsed row per
  country with its round count, generations and how many rounds are selected;
  it opens onto its rounds, latest first. Searching, "selected only", or a list
  of one country opens everything that matches.
- **Headings on dark sections were unreadable.** The FAO theme colours headings
  a dark grey, and `src/fao-adaptation.css` whitens them only on an allowlist of
  dark surfaces. The workspace hero and the `/data` call-to-action band were not
  on it, so their headings rendered grey on navy. Both are added, with explicit
  colours in their own rules as well, and the allowlist now says in capitals
  that every new dark surface must join it.
- The combined grant-and-household licence wording is plainer: "…and a temporary
  grant issued following your request."
- `docs/data_access_restructure.md` section 15 plans the V3 pilot-to-production
  swap.

## 2026-09-21 - Licence framing follows the access path actually held

- The microdata licence now takes an explicit access state — `none`,
  `temporaryGrant` or `householdGroup` — instead of a single `householdData`
  flag. A temporary-grant holder, whose `householdData` is deliberately false,
  was being shown "open the request form" beneath the grant they already held,
  with the citation obligation hidden; a household-data group member was told
  they had accepted the conditions "when requesting access", which may never
  have happened. The grants component reports whether an active grant exists,
  so the licence frames the same grants the user is looking at rather than a
  second discovery that could disagree.
- An account holding both a temporary grant and household-data access gets its
  own framing, naming both. Letting the grant wording stand in for both left the
  group collections outside the stated scope of the conditions.
- The ten-survey limit is described as the standard account limit on `/data`
  and in the guide. Contributor packages are bounded by the larger budget of
  records and data files, as the workspace already applied.

## 2026-09-21 - `/data` becomes the public overview; the workspace takes the rest

- `/data` is now a short public overview, identical signed in or out apart
  from the hero action: aggregated data against household microdata (who can
  get each and what is required), three steps to the data, the questionnaire
  generations as a timeline chosen for you, and the route into the survey data
  workspace. It lists no dataset and requests no protected item metadata. The
  `#aggregated` and `#microdata` anchors country pages link to are kept.
- Everything the old signed-in `/data` carried moved into `/data/surveys` in
  the same change, so no member loses access in between: temporary grants,
  household microdata collections, the FAM and request routes and the full
  microdata licence in the microdata tab; source datasets, boundaries,
  documentation and API tools under technical resources.
- `GRANTS_ROUTE` now sends an accepted grant recipient to
  `/data/surveys#temporary-microdata`, and the workspace opens its microdata tab
  on that hash — a hidden panel could not have been scrolled to.
- The microdata terms are one component, `MicrodataLicence`, rather than markup
  inside a page, so the workspace and any later page cannot carry diverging
  copies.
- `/data/guide`: the download steps now follow the survey-first flow; the claims
  about collapsed generation blocks and copying citations from the workspace are
  gone; English, French and Spanish citations all live in the guide.

## 2026-09-21 - Complete register reads and preflight focus

- The collection-date lookup now pages through the survey register in order
  instead of reading a single page. A truncated read would have reported a
  survey on a later page as having no recorded dates — a false statement in the
  manifest, not merely a missing one. If paging stalls or runs away, the lookup
  fails explicitly and the package records that the register could not be read.
  A full page continues the read even without `exceededTransferLimit`, which an
  explicit record count can suppress; the register's `maxRecordCount` is 2 000,
  equal to the requested page, so a short page reliably marks the end.
- Counting records now ends by moving focus to the preflight verdict: either
  what blocks the download, or confirmation that the package is ready with its
  record and file count. Focus previously stayed on the re-enabled Count button.
- Changing the selection or themes now also clears a "cancelled" outcome, which
  otherwise lingered to describe a package that no longer existed.
- `src/services/monitoring.test.ts` is new: `monitoring.ts` previously had no
  tests at all.

## 2026-09-21 - Genuine cancellation, collection dates and the final package review

- **Correction to the entry below.** It said compression moved to fflate's
  worker-based `zip` so Cancel worked during compression. That was false for
  this data: fflate compresses every file under 160 000 bytes with
  `deflateSync` on the calling thread, which is nearly every survey CSV, so the
  page still froze and an abort could not be heard until compression finished.
  Compression now runs in a dedicated worker
  (`src/services/bundleCompression.worker.ts`) that Cancel terminates outright.
  Verified in a browser: aborted 20 ms into compression, the build settled as
  cancelled at 21 ms and the worker was terminated.
- The cancellation signal now reaches every request in flight — the schema
  read, each count and each page of rows — through a new `signal` option on the
  protected requester, instead of being checked only between slices. An abort
  surfacing from the network layer is reported as a cancellation, not an error.
- Aggregated packages no longer link microdata documentation. Documentation
  entries in the resource manifest now declare an `audience`, and the package
  takes only `aggregate` and `both`, failing closed on anything unlabelled. The
  V2 microdata codebook and both archived V1 microdata items were previously
  linked from aggregated packages.
- The package budget is now named for what it counts, `dataFiles`, matching the
  unit the Download button names. The archive's full entry count follows from it
  exactly — three per data file, two per survey, three at the root.
- Every survey's collection period is recorded in the manifest and `survey.txt`,
  from the public survey register. Rounds are numbered per country across the
  whole programme, so country and round identify one register row. A register
  outage leaves the dates blank with the reason written down, and does not fail
  an otherwise valid package.
- Before generating, the review states the archive name, contents, licence,
  omitted combinations, any test-data warning and whether preflight passed. When
  the build ends — ready, failed or cancelled — focus moves to the outcome.

## 2026-09-21 - Gate package downloads on a complete preflight

- Download now enables only when every selected survey is confirmed, the current
  record counts cover exactly the package, no count failed, and the total is
  within budget. It was previously enabled with no counts at all, and a
  selection left unconfirmed by a failed source could be dropped from the
  archive without a word.
- Package budgets bound the whole operation, not just each file: 50 000 records
  and 60 files for members, 200 000 and 250 for contributors. They are set from
  the probe's largest table, 2 698 rows across every survey, so they stop a
  pathological case without touching real use. The builder re-counts and
  re-checks the budget itself before fetching any rows.
- Compression moved from the blocking `zipSync` to fflate's worker-based `zip`,
  so Cancel works during compression too.
- Every data file now ships with the schema of its own layer. A multi-theme
  survey previously received the first theme's schema for every CSV.
- `resources.txt` links the generation's published field descriptions and
  codebooks from the resource manifest, and states plainly when a generation —
  V3 today — has none, rather than promising links it did not contain.
- The access summary reads "confirmed so far" rather than "available" while any
  source is pending or unreachable, and derives its source states from
  production sources only, so a failing test source cannot mark the production
  total incomplete.

## 2026-09-21 - Survey package builder

- `src/services/surveyBundle.ts` builds one archive with folders, never nested
  zips, and lays a single survey out exactly as it lays ten out, so a script
  written against one package works against every package.
- Each survey folder carries `survey.txt`, `data/` with one CSV per theme
  filtered to that survey, and `metadata/` with `fields.csv` and
  `layer-schema.json` generated from the authoritative layer definition plus
  `resources.txt` for documentation that cannot be fetched. The root carries
  `README.txt`, `manifest.json` and `LICENCE.txt`.
- The manifest records item, layer, filter, record count and access date, with
  the query endpoint and its parameters stored separately so no token-bearing
  URL is ever written, and no account name in the archive at all.
- Transactional: a slice over the 20 000-record browser limit, or any failed
  request, aborts before compression. No partial archive is ever handed back as
  though it were complete, and the selection survives the failure.
- Test-data packages carry `TEST_DATA` in the archive name, every folder name
  and every CSV name, with the warning repeated in `survey.txt` and `README.txt`.
- Staged progress (checking access, reading schema, downloading, adding
  documentation, compressing) with cancellation, announced through `aria-live`.
- `fflate` loads as a separate chunk, fetched only when a package is built, and
  `fetchLayerRows` / `rowsToCsv` are now shared with the explorer's download
  path rather than reimplemented.

## 2026-09-21 - Thematic selection and package review in the survey workspace

- Step 2 offers all available themes or a custom choice, and every theme states
  its reach against the current selection in words ("available for 2 of 4
  selected surveys"), never by colour.
- Step 3 reviews the package before anything is built: survey, questionnaire,
  included themes, files, records and notes. Omitted combinations are named,
  and "not collected for this survey" is kept distinct from "could not be
  retrieved" — a fact about the survey against a failure that may clear.
- Record counts are measured on request rather than on every click, since a
  full selection is fifty queries, and are discarded whenever the selection or
  the themes change so a stale estimate cannot be read as current.
- `surveySliceWhere` now defines a survey's slice of a thematic table once, so
  the counted estimate, the eventual download and the manifest cannot diverge.
  Discovery keeps the country and round field names it resolved, per generation.

## 2026-09-21 - Read-only survey data workspace at `/data/surveys`

- Added the workspace route: a sign-in gate that returns the visitor to the
  workspace rather than `/data`, an access summary that never presents a partial
  count as a total, and a progressive survey picker that fills in as sources
  confirm.
- Selection is capped per package (ten for community members, uncapped for
  contributors), with only unchecked rows locking at the cap. It survives a
  refresh through versioned stable keys in `sessionStorage`, is revalidated once
  discovery settles, and says when an unavailable survey was removed.
- Test-data mode is opt-in from the technical section, carries `?test=1`, and
  shows the simulated surveys *instead of* the production ones rather than
  beside them. With its own selection scope on top, no sequence of clicks mixes
  the two populations, and the access count stays production-only in both modes.
- Selections are scoped to the signed-in account and are only pruned after a
  complete discovery: a source that fails leaves the selection intact and
  reports it as unconfirmed, rather than deleting it and calling it unavailable.
- The microdata card asserts no access level. Temporary grants and the
  household-data group are separate authorization paths and neither is read
  here yet, so the copy is neutral and points to the microdata section.
- The mode tabs follow the keyboard contract: roving `tabindex`, arrow-key
  navigation, and both panels mounted with the inactive one hidden.
- Discovery now separates access completeness from row-level warnings
  (`warningSourceCount`, `unavailableSourceCount`), drops rows with no country
  code silently while counting them, and releases progress listeners through an
  `AbortSignal` so an unmounted page leaks nothing.
- `/data`, `/data/:datasetId`, `/data/grants/:datasetId` and the `?country=`
  and `?round=` deep links are unchanged.

## 2026-09-20 - Ground the survey-first data workspace in live services

- Measured the authenticated V1 and V2 aggregate sources and recorded their
  canonical survey fields, resolved layers, row/schema sizes, pagination
  implications and browser response times in the data-access restructure plan.
- Added the generation-aware survey discovery contract. It merges themes on
  `generation + adm0_iso3 + round`, preserves named partial and access states,
  reveals sources progressively, excludes V3 test records by default, paginates
  ordered distinct queries without silently truncating at the safety ceiling,
  and caches protected results only in memory for the active requester.
- Verified in the authenticated explorer that V1 and V2 expose numeric round
  values. Invalid or null survey identities are now counted and reported as a
  partial source while valid rows remain available; declared administrative
  coverage is explicitly distinguished from coverage measured from the layer.
- Covered the contract with focused tests; no route or visible data-access UI
  has changed yet.

## 2026-09-15 - Recent releases on the Living Shock Atlas

- The hazard impact atlas marks products released in the last six months with
  OCHA humanitarian icons (CC0), one per shock type on a coloured disc,
  on every country a product covers, up to three per
  country with a "+N" count. "Released" reads `created`, not `modified`. When
  the window holds fewer than five products, the latest five are shown.
- Symbols open the product; hovering or focusing one names it in the caption.
  A toggle, a legend of the shock types shown and a list of the same releases
  sit under the map, and follow the region and shock filters. Multi-country
  products without country categories appear only in the list. Hovering or
  focusing a release card enlarges and rings its symbols on every country and
  fades the others.

## 2026-09-15 - Twenty-two hero photographs revealed in rising strips

- Each homepage hero photograph now rises over the previous one in six
  staggered columns, like bars in a chart, replacing the crossfade. Reduced
  motion still keeps the first photograph.
- Ten FAO Flickr photographs join the sequence (DRC, Afghanistan, Central
  African Republic, Syria, Pakistan), interleaved with the existing twelve.
  The Pakistan sheep flock was straightened by 4°; at 1,547 px its largest
  variant is 1,024 px.
- Approved microdata users see the full licence, the DIEM citation and the
  request to report derived products in the Microdata section.

## 2026-09-11 - Frame the homepage popup

- The homepage campaign popup sits in a thin white mount with a navy hairline
  outside it and a soft two-layer shadow, so it no longer dissolves into the
  navy hero or floats loosely over white sections.
- The homepage hero slides drift with a composited transform inside a clipping
  layer instead of animating `object-position`, which repainted every frame
  and stuttered on the first slide while the page was still loading. The
  second photograph now mounts after 3 seconds, so it no longer competes with
  the first.

## 2026-09-11 - Refocus the product communication strategy

- Shortened the shareable strategy and restored the original launch plan as
  its central content.
- Kept VISTA within the EVE 2.0 launch, removed the questionnaire template from
  the public product campaign, corrected the legacy household references to the
  former Monitoring System app and old dashboards, and simplified the EVE 2.0
  capability message.
- Extended post-launch support beyond intensive champion-country work to an
  appropriate online or regional support offer for every DIEM country.

## 2026-09-11 - Establish cross-product launch strategy context

- Added a focused `docs/launch_strategy/` area for coordinating the launch of
  the new DIEM Hub, Household Survey Explorer, EVE 2.0, VISTA and the household
  survey questionnaire template.
- Recorded the agreed two-stream campaign model, relative T0-T6 milestones,
  institutional channels, country targeting, OER event, training options and
  measures of adoption without assigning fixed calendar dates.
- Added a concise shareable communication-strategy source for the accompanying
  Word document and routed future launch work through the context index.

## 2026-09-11 - Rotate fieldwork photographs on the homepage hero

- The homepage hero now crossfades between twelve FAO photographs every 6
  seconds, with a slow pan inside each and no controls. It opens on the DRC
  round 8 phone interview (also what reduced-motion visitors keep) and mixes
  interviews in the Central African Republic, Guatemala and Colombia with the
  hazards DIEM assesses (the 2023 Syria earthquake, the 2024 Bangladesh Haor
  flood), cultivation (rice panicles on the Ndjili, DRC) and DIEM staff. No
  single respondent stays the face of the site.
- Photographs come from Flickr originals of at least 1600 px, so none is
  upscaled in the desktop hero; the one exception is the Bangladesh flood, the
  largest flood photograph in the galleries at 1280 px.
- Slides are mounted one ahead of the one showing, so the first paint loads a
  single photograph; later slides load at low fetch priority, and a hidden tab
  does not cycle. The credit follows the photograph on screen.
- Every slide pans, the first included: the pan starts just after a slide
  becomes active, so the slide shown on arrival no longer sits still.
- The Contact hero credit now names the photographer, Cécile Barrière, as the
  Flickr caption requires.

## 2026-09-11 - Centre the country flags on product cards

- Small country flags on catalogue, country and monitoring cards no longer
  inherit the FAO theme's 32x24 box with side and bottom margins, which drew
  the SVG from its corner, shifted every flag and clipped Nepal's pennants.
  One rule in `styles.css` now fits each flag whole and centred in a 20x15
  box, outlined along its own shape instead of framed, replacing the three
  per-page overrides.
- Country pages show the same small flag on the ISO code line above the
  country name. The cross-country page, which reads GLOBAL, has none.

## 2026-09-11 - Sync Hub community roles by difference

- The internal AGOL notebook that copies Hub community accounts into the FAO
  access groups is now versioned at
  `scripts/agol_notebooks/diem_community_management.ipynb`, without outputs or
  passwords, with a README.
- It no longer removes and re-adds every user in every run (about 3,600
  requests, two hours at 3,000 users). It reads each group once by fixed ID,
  looks up details only for new users, and writes only differences: additions
  first, then removals. It adds dry-run mode, a self-test, a guard against
  large removals, a check that "departed" accounts are really gone before any
  deletion, and result checks that fail the task on any rejected change.
  Roles stay exclusive and are managed only in the role table.
- All four target groups are addressed by fixed ID and checked against their
  titles. The AGOL dry run confirmed the previous Followers title search
  resolved to the same group, `3581cdd013a048e1b69a12fdf4cf186f`.
- `/data` and `/data/guide` now say access arrives within 15 minutes, matching
  the planned schedule, instead of "about ten minutes".

## 2026-09-11 - Show a field interview on the homepage hero

- The homepage hero replaces the 700 px ArcGIS-hosted farmer silhouette with
  FAO's 2022 Guatemala photograph of an enumerator interviewing a farmer on a
  smartphone beside a maize field (Pasac II), served through `HeroImage` with
  alt text and a Flickr credit. The master is stored at 2560 px and cropped at
  40% so the enumerator's face and phone stay in the band.
- From 1024 px up, the photograph starts 32% of the way in and fades up from
  the navy, so the interviewed farmer sits beside the search box instead of
  under it and the square master is shown less tightly cropped. Below 1024 px
  the hero drops its desktop minimum height and ends 44 px under "Browse by
  country", removing the empty navy band and the view down to the ground.
- `defaultProgrammeSlides[0].imageUrl` no longer drives the hero; the slides
  still seed the promotions state.

## 2026-09-11 - Photograph the Contact and Flood analysis heroes

- The Contact hero now carries FAO's July 2025 DRC field-mission photograph of
  the DIEM team talking in a crop field, under a translucent version of its
  blue gradient, cropped at 28% so the faces stay in the band.
- The Flood analysis hero replaces the 2020 Bangladesh photograph with FAO's
  June 2024 Haor flood photograph of a woman and child wading under an
  umbrella, now with alt text and a Flickr credit.
- Retired `bangladesh-flood-2020`. The DRC master is stored at 2560 px rather
  than the 5184 px original.

## 2026-09-11 - Show face-to-face interviews in the survey heroes

- The Surveys catalogue banner (`/monitoring-system`) now uses FAO's Afghanistan
  round 10 photograph of an enumerator interviewing a farmer outside his home,
  with the pair in the right third where the navy wash is lightest.
- Both `/data` heroes now use FAO's Afghanistan photograph of an enumerator
  recording a face-to-face interview on a smartphone. The master is 999 px wide,
  so it ships at 640 px only; on the signed-out gate the preview cards cover the
  pair, as they did the previous photograph.
- Retired `afghanistan-daikundi-survey-2023` and
  `afghanistan-household-survey-round-10-2025`. The hero size test now checks a
  narrow master's widest variant instead of assuming a 1024 px one.

## 2026-09-11 - Explore public catalogue datasets without signing in

- Public feature services in the catalogue (for example the three EVE master
  tables) now open in the dataset explorer at `/datasets/<id>`: filters, record
  preview, CSV/Excel/GeoJSON downloads, API links and Python/R scripts, with no
  sign-in. The legacy `/datasets/<id>_<layer>/explore` address works too.
- Their product pages lead with **Explore and download data** instead of
  sending readers to the bare FeatureServer page, which stays as a secondary
  link.
- `/data` and its protected explorer are unchanged. See
  `docs/data_access.md#public-dataset-explorer`.
- Every dataset explorer's record preview now has a horizontal scrollbar above
  the table as well as below it, kept in sync, and the table scrolls inside a
  bounded height with a sticky header, so wide schemas can be browsed with the
  column names in view.

## 2026-09-10 - Add regional matrix context and About fieldwork image

- The Countries publication-matrix heading now names the selected region.
- Replaced the About hero with FAO's 2023 DIEM Impact photograph from the Democratic Republic of the Congo, framing the women cleaning and sorting fish as the visible subject.

## 2026-09-10 - Clarify regional state and hero subject

- Shifted the Countries hero farther down so both Data in Emergencies shirt labels remain fully in frame.
- Increased the selected-region contrast on the hazard-impact atlas and named the active region in both downstream collection headings.

## 2026-09-10 - Correct regional controls and Countries hero crop

- Moved hazard-impact regional controls above the Living Shock Atlas map to match the Countries atlas interaction.
- Shifted the Countries hero photograph downward so the white Data in Emergencies shirt lettering remains visible.

## 2026-09-10 - Add regional atlas navigation

- Added regional filtering to the hazard-impact assessment library and removed its redundant yearly overflow count.
- Country and hazard-impact atlases now fit the selected region instead of only dimming countries outside it.
- Expanded EVE as Events Visualization in Emergencies and VISTA as VIIRS Surface Water Temporal Atlas on the flood-services page.

## 2026-09-10 - Refine related-product navigation and data labels

- Expanded homepage country links to include both the flag and country name, with visible hover and keyboard-focus treatments.
- Replaced the browser-native related-products confirmation with an FAO-styled in-page dialog.
- Removed the live UTC clock from the household survey arrivals and departures board.
- Shortened the household monitoring filter defaults to `All` and simplified the signed-out data-access preview and account copy.

## 2026-09-10 - Refine navigation and homepage discovery controls

- Survey catalogue Explorer buttons now share a fixed desktop column and read
  "Open in Household Survey Explorer".
- The homepage names the household monitoring system in full, removes the
  redundant ribbon play/pause button, and shows only round edition badges in
  Recent publications. Country flags and evidence-pathway tags there confirm
  before opening the related country page or filtered catalogue.
- The slim corporate utility bar is removed. Its FAO emergencies and resilience
  link moves into the footer sitemap, and the main navigation uses sentence case
  for "Household surveys".

## 2026-09-10 - Reassign catalogue, country, data and impact hero photography

- The field-team photograph with visible Data in Emergencies shirt lettering
  moves from the survey catalogue and data access to the Countries header.
- Data access now uses the Afghanistan smartphone-interview photograph; the
  Household Surveys Catalogue uses FAO's Afghanistan round 10 fieldwork image;
  and Hazard Impact uses FAO's northwest Syria post-earthquake assessment
  image. Flickr credits travel with all four photographs.
- The two new FAO masters have responsive AVIF, WebP and JPEG variants and
  descriptive alternative text.
- The Household Surveys Catalogue and Data Access hero photographs stay fixed
  behind their clipped sections on desktop, revealing different areas as the
  page scrolls; mobile and reduced-motion views keep a static image. The Hazard
  Impact crop is shifted down to retain more of the damaged building.

## 2026-09-10 - FAO house style for dates and figures; earlier, gentler popup

- Every date the Hub prints now reads day, full month, year ("12 June 2024"),
  from one formatter in `src/lib/format.ts`. Short months and the US order on
  cards, product pages, the dataset explorer and the catalogue read time are
  gone.
- Thousands are separated by a non-breaking space instead of a comma
  ("2 049 380"), through `formatNumber`, including the hardcoded figures on the
  flood-services page and the download-limit copy.
- The homepage popup no longer waits for the evidence-in-focus section. It
  appears once the visitor has been on the page for 4.5 seconds and has
  scrolled 35 percent of a screen, and it fades in over 1.4 seconds instead of
  sliding in.
- Copy from the editor's review: the homepage headline reads "Evidence for
  decisions that can't wait" with no full stop; the hero link reads "Browse by
  country"; the search placeholder says "product" instead of "resource"; and
  "Flood services" is "Flood analysis" in the header, footer, homepage card,
  page title and eyebrow. The `/flood-services` address is unchanged. The
  homepage's "Recently added to the catalogue" section is "Recent
  publications", and "Start with the evidence you need" is "Where to start",
  whose cards no longer describe how their content is indexed. Homepage
  labels: "Complete collection" is "Publication catalogue" and "Evidence in
  focus" is "DIEM products". In the homepage statistics, "Evidence published"
  is "Publications", "Countries with evidence" is "Countries", and the
  footnote under the figures is removed.
- Header menus: under Household Surveys, "Surveys catalogue" is "Catalogue"
  and "Household Survey Explorer" is "Survey explorer"; under About DIEM, the
  descriptions read "Purpose, approach and use cases" and "DIEM in action".
- Survey catalogue: the pipeline section is "Published and forthcoming
  surveys", listing rounds "in order of release".
- Hazard impact assessments hero: "Measuring the impact of shocks and crises",
  a shorter introduction, and "Open the Living Shock Atlas". The latest
  assessments lose their explanatory line; the atlas prompt reads "Select a
  highlighted country to view available products."

## 2026-09-10 - Cite fixed publications and living products differently

- Following the FAO publications editor's review, product citations now take
  one of two forms. Fixed publications (PDFs, document links, spreadsheets and
  other files) cite as `FAO. Year. *Title*. Rome. URL.`, with no container and
  no access date. Living products (StoryMaps, dashboards, web apps, Hub pages,
  web maps and services) cite as `FAO. Year. Title. In: *DIEM Hub*. Rome.
  [Cited date]. URL.` The form is chosen by ArcGIS item type; unknown types
  cite as publications.
- The inferred programme series (`DIEM-Monitoring`, `DIEM-Impact`, EVE, ...)
  no longer appears in product citations, and the container is `DIEM Hub`
  rather than `Data in Emergencies (DIEM) Hub`.
- The page italicises the publication title or the Hub's name as the editor's
  examples do; copied text is unchanged plain text.
- A borrowed round now joins the title (`…, Round 8`) instead of following it
  as a separate sentence.
- The collection citations on `/data` and `/data/guide` are generated from the
  same model instead of four handwritten strings. French now reads `Dans :`
  in product citations too, matching the data workspace.
- The author remains `FAO` by policy; the year remains the ArcGIS creation
  year. See `docs/services_and_data.md#citations`.

## 2026-09-09 - Make country dates publication-only

- Replaced country **Latest update** dates with **Latest publication** dates.
  Present and future figures now use only the newest discoverable product's
  ArcGIS creation date or the newest validated, public monitoring-round
  publication date.
- Product metadata modifications and published country-editorial edits no
  longer move the date. Country directory cards and map summaries now use the
  same publication-only wording and value as the country page.
- Added a regression test using Mali's May publication / August metadata-edit
  pattern to keep mutable ArcGIS metadata out of the calculation.

## 2026-09-09 - Show the complete homepage search suggestions

- Removed the homepage hero's overflow crop so the existing autocomplete list
  can overlay the following section. The search still returns its intentionally
  bounded, ranked set, but later suggestions and the “See all results” action
  are no longer hidden below the hero edge.

## 2026-09-09 - Remove false bars from flood assessment cards

- Made each flood-assessment link fill its complete grid cell. The grey grid
  background now appears only as the intended one-pixel separators instead of
  as thick bars beneath cards whose neighbour wraps onto an extra line.

## 2026-09-09 - Limit the country-card hover underline

- Prevented the global anchor hover decoration from underlining every label in
  a country card. Hover now underlines only the country name while the card's
  border treatment and keyboard focus outline continue to signal that the
  complete card is interactive.

## 2026-09-09 - Fix two link colours the FAO stylesheet was overriding

- The country hero's **Countries** breadcrumb was dark blue on dark blue, at a
  contrast ratio of 1.71:1. The gallery card's **View on Flickr** label turned
  navy on its navy chip the moment a reader pointed at it, at 1.01:1 - legible
  until hovered, then not.
- Both came from the same cause. The FAO adaptation stylesheet loads after this
  application's and declares `a { color: var(--fao-blue) }` and
  `a:hover { color: var(--fao-navy) }` at the same specificity as our
  `a { color: inherit }`, so it wins on order. Anything that relied on
  inheriting a light colour on a dark ground was affected.
- The breadcrumb link now takes the trail's own colour (5.39:1) and the chip
  states white on its own element rather than inheriting it (13.96:1), so a
  hovered ancestor cannot recolour it.
- A contrast sweep of every rendered link on the home, country and gallery pages
  reports nothing else below 4.5:1.

## 2026-09-09 - Name gallery cards for Flickr and resolve every wrapper

- Cards for a photo gallery are labelled **Flickr gallery** instead of
  **StoryMap**. The old label named the container the photographs were once
  wrapped in rather than what the link opens, and it stayed on the cards after
  the photographs moved to the gallery catalogue. Genuine StoryMaps, such as the
  hazard-impact stories, keep their label.
- A wrapper whose `legacy_item_id` has not been backfilled now resolves anyway:
  the Flickr album is read from the wrapper itself and matched against the
  catalogue's `flickr_url`. All 27 wrappers reach their gallery today, with no
  editorial action, in both album URL shapes ArcGIS holds. A recorded item ID
  still answers first, and remains what keeps an address working once a wrapper
  leaves the content group.
- `isPhotoGalleryWrapper` and `itemTypeLabel` in `src/lib/catalog.ts` are shared
  by the country cards, the catalogue cards and the product route, so one item
  is judged and labelled identically wherever it appears.

## 2026-09-09 - Resolve legacy gallery addresses to the gallery itself

- A Hub product address belonging to a retired StoryMap wrapper now resolves to
  the gallery it stood for, at `/photo-galleries?gallery=<id>`, instead of to a
  page whose only action opened the StoryMap. The reader reaches the Flickr
  album in one step, and the wrapper is out of the path while it is still in the
  content group as well as after it leaves.
- The join is the catalogue's own `legacy_item_id`, read as a list so a gallery
  that replaced two wrappers answers for both. Only a 32-character item id is
  accepted. A gallery published without a wrapper records nothing there and is
  unaffected, which is the expected state for everything published from now on.
- `/photo-galleries` accepts `?gallery=`, showing that one gallery with a way
  back to the full collection. An id matching no gallery falls back to the whole
  listing rather than an empty page.
- The gallery catalogue is consulted only for a product recorded as a photo
  gallery, or for an address that resolved to nothing, which is what a removed
  wrapper looks like. Every other product page makes no gallery request at all.
  A gallery-service failure leaves product pages resolving exactly as before.

## 2026-09-09 - Distribute photo galleries on country pages

- Country pages now read field photographs from the photo-gallery catalogue
  instead of the StoryMap wrappers that were created only to carry a Flickr
  link. Galleries keep their field date, carry no product type, pillar or
  `Catalog role` category, and are counted in no product total.
- `country_iso3` is read as a list, so one gallery can serve several countries.
  Codes may be separated by `;`, `,`, `/`, `|` or spaces, and a segment counts
  only when every word in it is a three-letter code: `Iraq and Lebanon` yields no
  assignment because `AND` is Andorra. A row with no code stays on
  `/photo-galleries` and reaches no country page, since absence is not a claim
  of global scope.
- Added a country band of at most three galleries, newest first, above the
  Evidence collection, linking to `/photo-galleries?country={ISO3}`. It renders
  nothing when a country has no galleries or the catalogue cannot be read.
- The gallery page filters by ISO3 and accepts `?country=`, so the country link
  lands filtered. Rows that record no code remain listed under All countries but
  no longer appear as their own picker option.
- Extracted the gallery card into `src/components/PhotoGalleryCard.tsx`, shared
  by both surfaces, and dropped a repeated `<country> | ` title prefix where the
  country is already named by the heading.
- One load now serves every gallery surface for fifteen minutes.
- The 27 StoryMap wrappers still in the content group are unchanged by this
  release; `docs/handoff.md` records the ArcGIS work that retires them.

## 2026-09-08 - Remove content-group references from the country page

- Dropped the "View source group" link from the resource library heading and the
  line about product classifications being maintained in the DIEM Hub content
  group. Both pointed editors-only detail at public visitors.

## 2026-09-08 - Add a shareable guide for current editors

- Added `docs/editor_guide_current.md`, limited to editorial actions available
  now. It gives direct links to each editable ArcGIS resource, exact publishing
  steps, field-specific HTML rules, rollback guidance and concrete examples
  checked against the current public country, popup, catalogue and photo-gallery
  records. Future or unprovisioned workflows are deliberately excluded.

## 2026-09-08 - Design review 2026-09-07: accessibility findings and the mobile journey

Third batch: the three accessibility defects the previous batch's axe pass
found, plus the two mobile-length items from §7.10 and J3.

- **The skip link had no target on ten routes.** `/about`, `/contact`, `/data`,
  `/data/guide`, `/flood-services`, `/monitoring-system`, `/monitoring`,
  `/photo-galleries`, `/data/:datasetId` and the 404 had no `id="top"`, so
  `href="#top"` pointed at nothing; only the JavaScript handler saved it, and
  only for a mouse. Every top-level `<main>` now carries the same target, and
  `/catalog/:id`'s divergent `id="main-content"` joins the convention. Keyboard
  activation moves focus into `<main>` on every public route.
- **Both interactive maps declared their own links presentational.** `CountryMap`
  and `ImpactAtlasMap` were `role="img"` wrapped around 51 and 43 country links
  — the role tells assistive technology the subtree is a picture, which is
  exactly the opposite of what those links are, and axe reported
  `nested-interactive` at serious impact. They are now `role="group"` with an
  `aria-label` naming the map and its coverage and an `aria-describedby` pointing
  at the existing `<desc>`. Every country stays keyboard reachable with its own
  name ("Chad, 36 products"); hover, focus, the live caption, selection, the
  dimmed-region treatment and the disclaimer are untouched. The selected country
  in the atlas now also carries `aria-current`.
- **`/catalog` skipped from `h1` to the card `h3`s.** The results are now their
  own `<section>` labelled by a visually hidden `<h2>` "Catalogue results",
  rendered in every state — loading, populated, filtered and empty — so the
  outline does not change shape while the group is being read. The heading is
  hidden rather than shown because the results line beneath it already says the
  same thing in numbers.

- **`/catalog` gains a mobile filter disclosure.** Six stacked controls took
  522 px of an 812 px screen and pushed the first card to y=1397. Below 620 px
  the five filters and the sort move behind one "Filters" control that carries
  the number applied; the search box stays beside it, because searching is why
  most readers arrive. Collapsed, the applied filters appear as removable chips
  in the words the controls use — `pathwayLabel()` and "No pathway assigned"
  included — each with its own removal name ("Remove country filter: Niger"),
  beside a "Clear all filters" action. Opening, closing, removing a chip and
  clearing all follow the established URL and history policy; the disclosure's
  own open/closed state is deliberately not in the URL. Disclosure, selects,
  chip removals and the clear action are all at least 44 px. The invalid-filter
  notice and progressive catalogue loading are unchanged, and the desktop layout
  is exactly as it was. **The first card now begins at y=1033 instead of 1450.**
  Sorting is summarised there too: a non-default sort produces its own chip in
  the words the control uses ("Oldest first", "Title A–Z"), counted in the
  badge, and its control offers "Reset sort: Oldest first" rather than removing
  a filter, because sorting by title excludes nothing. The default "Recently
  added" produces no chip, the visible search box stays out of the count, and
  "Clear all filters" resets the search, the filters and the sort together.
- **`/countries` opens at twelve cards on a narrow screen.** The directory was
  54 cards and about 17,600 px of the page's 21,300 px at 375 px. Below 720 px
  it renders one batch and a "Show 12 more countries" control that names how many
  it will add; the last press offers only what is left. Filtering always runs
  against all 54, so a search reaches a country that has not been revealed and a
  result set that fits the first batch is shown whole — "yem" returns Yemen with
  no control at all. The count distinguishes "Showing 12 of 54" from "54 match",
  the reveal resets when the region or the search changes, and it is not in the
  URL. Desktop still renders the full directory. **The page is 7,959 px at
  375 px, down from 21,334.**

Region continues to drive the atlas, the coverage matrix and the directory,
while the text search continues to narrow only the directory.

axe-core 4.10.2 now reports **zero violations** on `/about`, `/catalog`
(desktop, and mobile with the panel open and closed), `/countries` and
`/hazard-impact-assessments`.

## 2026-09-08 - Design review 2026-09-07: hero payload, `/countries` search and route descriptions

Second batch from `docs/design_review_2026-09-07.md`, covering §7.10, §7.14
item 4, and the hero-image and third-surface items in §7.15 / J6.

- **The three hero photographs are no longer shipped as camera originals.**
  `bangladesh-flood-2020`, `cyclone-freddy-madagascar-2023` and
  `zambia-drought-2024` were 4,000–5,700 px JPEGs totalling **9.18 MB** (8.75
  MiB), served identically to a 375 px phone and a 1440 px desktop.
  `scripts/optimize_hero_images.mjs` now pre-encodes each to AVIF and WebP at
  640/1024/1600/2048 plus one JPEG fallback, and the new `HeroImage` component
  delivers them through `<picture>` with `sizes="100vw"`. Nothing is cropped:
  the variants keep the source aspect ratio and the framing stays with
  `object-fit`, so the editorial composition is unchanged. **A page view now
  fetches one file of 15–29 kB at 640, 39–127 kB at 1024 or 128–262 kB at 2048
  — between 92 % and 99 % less than before.** The masters moved to
  `assets-source/heroes`, outside `src` and outside the deployment allowlist in
  `scripts/sync-web-repository.ps1`, so the deployment repository receives the
  3.80 MB of variants and not the 9.18 MB of originals. `sharp` is a pinned
  devDependency and regeneration is `npm run optimize:heroes`; the variants are
  committed, so a clean checkout builds without running it.
  `src/assets/heroes/heroes.json` is the single source of the widths, the
  fallback width, the encoder quality and each master's dimensions, read by both
  the generator and `HeroImage`, so the two cannot drift; the generator refuses
  to run against a master whose size disagrees with the manifest and deletes
  variants the manifest no longer declares. `src/components/HeroImage.test.ts`
  asserts every declared variant is present.
- **`/countries` has an `<h1>`.** The outline began at "H2 Where DIEM works", so
  neither a screen reader nor a search result had a title for the document. The
  reinstated hero uses the `.countries-hero` styles the stylesheet already
  carried.
- **`/countries` has a country search.** A directory of 54 countries had six
  region buttons and no text filter. The new input matches on country name and
  ISO3 — accent- and case-insensitive on the name, prefix on the code, exact on
  ISO2 — and is the tab stop immediately before the cards. Matching is a pure
  helper, `src/lib/countryDirectory.ts`, with unit tests. The card design is
  unchanged.
- **Region is in the URL and validated.** `?region=` round-trips, so a filtered
  atlas can be shared and Back restores it, and it is checked against the
  regions the catalogue actually contains using the shared
  `src/lib/catalogFilters.ts` helper: an unknown region is read as "All
  regions", dropped from the URL and named in the same dismissible notice
  `/catalog` uses. History policy matches the rest of the Hub — region buttons
  push, search keystrokes replace.
- **The directory's empty state says which filter missed.** "No country matches
  “zzz” in Africa" with a Clear filters button, rather than "No countries are
  available for this region" when it was the search term that found nothing.
  The count line announces (`aria-live="polite"`). The region continues to drive
  the atlas and the publication matrix, which are statements about coverage; the
  search narrows the directory beneath them.
- **One tab stop per assessment card.** The third surface named in the review:
  the dossier image on `/hazard-impact-assessments` was a second focusable link
  to the destination "Open assessment" already reaches. It is now an empty
  overlay, out of the tab order and out of the accessibility tree, still
  clickable with a pointer; the shock badge stays in the accessibility tree, and
  the assessment title moved onto the accessible name of the remaining link, so
  a list of links is no longer sixteen identical "Open assessment" entries.
- **Nine routes gained their own meta description**, replacing the homepage text
  they inherited: `/about`, `/contact`, `/data`, `/data/guide`,
  `/data/:datasetId`, `/flood-services`, `/hazard-impact-assessments`,
  `/monitoring-system`, `/monitoring` and `/photo-galleries`. Each describes what
  is on that page; none adds structured data, because none of them describes a
  single catalogued thing. The dataset explorer's description names no dataset,
  since it is written into the document for anyone.
- **A route with no description of its own now restores the `index.html`
  baseline** instead of keeping the previous route's text: client-side
  navigation updates meta tags in place, so the 404 reached from a product page
  used to carry that product's description. `usePageMetadata` also now removes
  only the `robots` tag it wrote itself. `useDocumentTitle` was deleted: every
  route calls `usePageMetadata` directly and it had no remaining callers.

## 2026-09-08 - Design review 2026-09-07: URL state, invalid filters and card accessibility

Implements the low-cost recommendations from `docs/design_review_2026-09-07.md`
§7.11, §7.12, §7.15 and journey J6.

- **Country page state is now in the URL.** Pagination moved from local React
  state into `useSearchParams`, so page 2 of `/countries/ner` can be shared and
  reached with Back. History policy matches `/catalog`: typing in the search box
  replaces the entry, while selects, pathway tiles, product tiles, sorting and
  page turns each create one. Any filter change drops the page it was counted on,
  and a page left beyond the last one is corrected in the URL rather than only in
  the render.
- **The results heading is brought into view after a pathway or product-tile
  filter as well as after pagination**, and not on first render, so arriving on a
  filtered link does not scroll. The tiles sit roughly 500 px above the results
  they change.
- **`/countries/:iso3` gained the "No pathway assigned" tile** that `/catalog`
  already had, with the same filtering behaviour. The Niger tiles summed to 32
  against a stated 33; they now close. The tile is absent when the count is zero,
  so it never states a gap that does not exist.
- **The country results line reads the pathway through `pathwayLabel()`** and
  carries `aria-live="polite"`. It printed the stored `Seasonal calendar` where
  every control says "Agricultural calendar", and filtering announced nothing.
- **Unknown URL filter values no longer apply silently.** `/catalog` and the
  country page validate `pathway`, `product`/`type`, `country`, `year` and `sort`
  against the values the controls can currently produce. An unrecognised value is
  read as the default, removed from the URL, and named in a dismissible
  `role="status"` notice; the superseded `No pillar assigned` still resolves to
  `No pathway assigned` rather than being dropped. Validation is suspended until
  the content group has been read in full, so a value missing from the first page
  of a progressive load is not mistaken for a value that is gone. New shared
  helper: `src/lib/catalogFilters.ts`, with unit tests.
- **A malformed product address is no longer reported as a withdrawal.**
  `/catalog/not-an-id` said "This product is no longer published", the same page a
  genuinely withdrawn item gets. Item-id validity is now a named predicate
  (`isCatalogItemId`), tested, and the two states have separate copy. Both carry
  `noindex`; live re-resolution and the withdrawal copy for real item IDs are
  unchanged.
- **An unknown `/data/:id` shows the Hub's not-found page**, signed in or out,
  instead of "Sign in to explore this dataset", which read a dead link as a
  permissions problem. Known IDs keep their named sign-in gate and their
  authorization behaviour exactly as before; no protected metadata is exposed and
  temporary grant routes are exempt.
- **One tab stop per card.** The card image was a second focusable link to the URL
  the title already links to, costing 32 stops for 16 cards. It is now an empty
  overlay link, out of the tab order and out of the accessibility tree, still
  clickable with a pointer. The product-type badge, edition and country text stay
  in the accessibility tree because they sit outside it. Applied to
  `CatalogContentCard` and the country resource card.
- **Smaller fixes.** `aria-autocomplete="list"` on the search combobox; language
  chips raised to the 24 px minimum target (WCAG 2.2 AA 2.5.8); the product
  breadcrumb's last crumb now names the product, clipped with a CSS ellipsis and
  complete in the DOM; `navigator.clipboard.writeText` failures are caught,
  select the citation and say which keystroke copies it, instead of producing an
  unhandled rejection and a button that does nothing.


## 2026-09-07 - Install Firebase Function dependencies during deployment

- The manual deployment workflow now installs the separately locked
  `functions/` dependencies before invoking Firebase. Previously it installed
  only the React application's root dependencies, so Firebase could not find
  `firebase-functions` and stopped before deploying either Functions or Hosting.

## 2026-09-07 - Validate private microdata invitations inside the Hub

- Added a narrow Firebase Function contract for batching pending private-group
  IDs. It authenticates the caller with their own ArcGIS bearer token, derives
  their identity from `/community/self`, reads the private registry with
  server-only secrets, and returns only group IDs for live, complete grants.
- An unreadable private invitation that passes that validation now uses the
  existing direct POST acceptance and membership-confirmation flow. Backend
  failure continues to fail closed to the ArcGIS notifications fallback.
- Extended the guarded web sync and manual deployment scaffold for the exact
  same-origin API rewrite. No credential was added and nothing was deployed.

## 2026-09-07 - The microdata invitation becomes a modal

- A pending grant invitation was a thin strip under the header. That is the
  wrong shape for what it is: the seven days start when the invitation is
  issued, so a recipient who scrolls past the notice loses time they cannot get
  back, and the accept button sat far enough from the sentence explaining it
  that the two read as unrelated. It is now a centred modal with the action
  beside the explanation, styled as an important action rather than an error —
  an approved grant is good news that happens to arrive on a clock.
- Confirmed grants offer "Accept invitation and open data". On success the
  dialog closes, a success notice appears, and the Hub navigates to
  `/data#temporary-microdata`; the grants section scrolls itself into view once
  discovery has produced the bundle, so the button ends where it promises.
- An unverified private-group invitation offers "Open ArcGIS notifications" and
  no acceptance control at all. ArcGIS will not describe a private group to a
  non-member, a title is not evidence of who created the group, and that
  restraint is now asserted in the tests rather than only in the code.
- "Remind me later" closes the dialog for the visit and leaves a header
  indicator that reopens it; the dialog returns on the next authenticated visit.
  The dismissal lives in React state and is written nowhere — on disk it would
  go on hiding a live, expiring grant, and the recipient would never learn why
  nothing arrived. An accepted, withdrawn or expired invitation removes both.
- Accessibility: dialog semantics with `aria-modal` and labelled title and
  description, focus moved in on open, trapped while open and restored on close,
  Escape to dismiss, a warning that carries an icon and the words "Time limited"
  rather than relying on colour, and an entry animation behind
  `prefers-reduced-motion`. Nearly full-screen below 640 px.
- The acceptance path is untouched: the user's own token, POST only, strict
  response validation, membership read-back with bounded retry, and the
  access-change event only after a confirmed membership.
- Component tests are new here, so `vitest.config.ts` now exists to hold the
  test-side setup. It asks for React Router's module build, which Vitest
  otherwise resolves to a CommonJS file that cannot load. The tests render with
  React and `happy-dom` directly rather than Testing Library, whose CommonJS
  build cannot load this project's ES-module dependencies either.

## 2026-09-07 - Off the CDNs, first page first, and the catalogue under test

From `docs/design_review_2026-09-07.md`, recommendations 4, 7, 8, 9 and 17.

**No render-blocking third-party dependency remains.** The vendored FAO theme
opened with six `@import`s: five Google Fonts families and the Bootstrap Icons
stylesheet from jsDelivr. An `@import` at the head of a render-blocking sheet is
the worst place a dependency can sit - the browser cannot discover it until it
has parsed the whole bundle, then has to resolve a new origin, fetch a second
stylesheet and only then the font, which is four to six serial round trips
before first paint. It also sent every visitor's IP to Google and to a
commercial CDN from a page carrying FAO's own data-protection link, and made the
site's typography and every icon depend on two third-party origins staying
reachable in the contexts DIEM serves.

All six are now stripped at build time by `dropThemeNetworkImports`, extending
the plugin that already dropped three unused families. Open Sans and
Merriweather are self-hosted in `src/assets/fonts` (three woff2, 177 kB, all
variable so one file covers every weight; latin and latin-ext for Open Sans,
latin only for Merriweather, which the theme reaches only through blockquote and
story-card rules). Bootstrap Icons is replaced by `src/icons.css`: the seven
`bi-*` glyphs the codebase actually uses, as mask-image data URIs, 8.5 kB
against a 134 kB webfont. Regenerate either with `scripts/vendor-fonts.mjs` or
`scripts/generate-icons.mjs`.

Measured on the built stylesheet: `@import` count 3 to 0, and references to
`fonts.googleapis.com`, `fonts.gstatic.com` and `cdn.jsdelivr.net` all to zero.
Verified in the browser that both typefaces and all seven icons still render,
with no request to any of those origins on `/`, `/catalog`, `/data/guide` or a
product page. The masks use `mask-image` longhand, not the `mask` shorthand: a
`var()` inside a shorthand is validated only at computed-value time and resets
the whole declaration when it fails, which renders every icon as a solid square.

**Thumbnails stopped being upscaled.** `itemThumbnail` asked ArcGIS for `?w=800`
against 500 x 500 source images displayed in a 285 x 138 box. Measured on one
live file: 6,943 bytes unsized, 26,524 at `?w=400`, 66,582 at `?w=800` - so a
sixteen-card page spent about 0.95 MB on detail that does not exist in the
source. Now `?w=400`.

**The catalogue renders its first page instead of waiting for all nine.** A cold
load pages 900 records and transfers about 1.86 MB before anything useful
appears; on a 400 kbps link that is roughly 37 seconds of skeleton for a reader
who needed sixteen cards. `fetchCountryCatalog` now takes an optional
`onProgress` and publishes a usable catalogue after page one and after each page
that follows. Pages are still requested in parallel, so time to a complete
catalogue is unchanged.

This is opt-in and only `/catalog` opts in. A growing catalogue is right for a
result grid someone is waiting on and wrong for a surface that publishes a
figure: the homepage's "DIEM in numbers" would count up on screen, and a country
page would re-run its editorial and monitoring lookups against a new
`allResources` array on every page. Those four consumers are unchanged.
`CountryCatalog` gained `complete`, only complete catalogues are written to the
session cache, and while incomplete the results line reads "Still reading the
content group - counts will rise" rather than presenting a floor as a total.

**Discoverability.** `public/robots.txt` and a build-time `sitemap.xml`: 821
URLs - 12 static routes, 54 countries and 755 products - emitted by
`emitSitemap`. It gates on the same `Catalog role/Discoverable product` category
the product page enforces, so no URL that would answer "no longer published" is
advertised. The build reads the group over the network, which can never fail a
build: an unreachable group was tested and produced a warning plus a 12-route
sitemap, not an error. This is not a competing source of truth - the file holds
URLs and nothing else, and is rebuilt on every deploy.

`usePageMetadata` gained `noindex`, applied to the withdrawn-product and 404
states. Both answer HTTP 200 because the host serves `index.html` for every
path, so without the tag a withdrawn product stays indexed under a title it no
longer has. The tag is removed, not set to "index", when navigating client-side
to a real page.

**The catalogue's pure logic is under test**, and the tests found two live bugs.

`npm test` now runs 136 tests across 7 files, up from 38 across 2. New:
`lib/catalog.test.ts`, `lib/productFamilies.test.ts`, `lib/citation.test.ts`,
`lib/catalogSearch.test.ts` and `services/countries.test.ts` - covering date and
round inference, summary de-duplication, family grouping and language
precedence, citation form in three languages, search tokenising, the category
extractors, `itemHubLink`, and the progressive loader's contract. `happy-dom`
was added as a devDependency for the one function that parses HTML; it does not
enter the bundle.

Two defects the tests exposed, both fixed:

- **`itemRound` did not know the Spanish word.** The pattern covered `round`,
  `cycle`, `ronde` and `ciclo` but not `ronda`, so the nine Honduras, Colombia
  and Guatemala reports titled "Informe de seguimiento DIEM - Ronda N" carried
  no round at all: no edition badge, and an unsequenced row on the country round
  timeline, for all three Spanish-language countries. The two copies of the
  pattern are now one constant. Verified on `/countries/hnd`: four cards that
  showed no badge now read Round 5, 4, 3 and 4.
- **`itemTheme` and `itemCountry` were dead code with a latent bug.** Neither
  had a caller anywhere in `src/`; both were left behind when the homepage and
  catalogue moved onto publisher-assigned categories. `itemCountry` returned the
  entire title as a country name whenever the title had no " - " separator,
  which is 171 of the 900 records now in the group ("Flooding in Chad, 2023",
  "EVE 2.0 app"). Removed rather than tested, with a note saying why they should
  not come back.

**A correction to `docs/design_review_2026-09-07.md`.** Its reconciliation table
credits commit `3b94562` with making `itemLanguage` read the title marker before
the `DIEM-LANGUAGE` tag. That is wrong: `3b94562` changed
`scripts/categorize_monitoring_products.py` and the ArcGIS data, never
`src/lib/productFamilies.ts`. The runtime still trusts the tag first with no
cross-check. The 2026-09-03 finding was resolved in data, not in code - a live
check on 2026-09-07 found 0 of 75 tagged items disagreeing with their title
marker - so there is currently nothing for a cross-check to catch, but the guard
that review asked for does not exist. `productFamilies.test.ts` records the
precedence as it actually is.

Changed: `vite.config.ts`, `src/main.tsx`, `src/icons.css` (new),
`src/assets/fonts/` (new), `public/robots.txt` (new),
`scripts/generate-icons.mjs` and `scripts/vendor-fonts.mjs` (new),
`src/services/arcgis.ts`, `src/services/countries.ts`,
`src/hooks/useCountryCatalog.ts`, `src/hooks/usePageMetadata.ts`,
`src/lib/catalog.ts`, `src/pages/Catalog.tsx`, `src/pages/CatalogProduct.tsx`,
`src/pages/NotFound.tsx`, `src/catalog.css`, plus five new test files and
`happy-dom` in devDependencies.

Verification: `npm run build` and `npx tsc -b --force` pass; `npm test` runs 136
tests, all passing. Render-blocking CSS is 303.76 kB / 50.12 kB gzip, up 8.8 kB
for the inlined icons and down one webfont and two origins. Anonymous browser
checks at 375, 768 and 1440 px on `/`, `/catalog`, `/countries/ner`,
`/countries/hnd`, `/data`, `/data/guide`, `/hazard-impact-assessments`, a
product page, the withdrawn-product state and the 404: counts unchanged at 715
products and 54 countries, no console errors beyond the dev-server HMR socket,
and `document.body.scrollWidth` equal to `documentElement.clientWidth`
everywhere.

Still open from the same review: the mobile filter disclosure, the duplicate tab
stop per card, and the 251 FAO flag rules and 369 `www.fao.org` asset references
the theme still carries - those were left alone because trimming them to the 54
countries in use would break the moment a 55th appears.

## 2026-09-07 - The access window runs from issuance, not from acceptance

- ArcGIS policy changed: a temporary grant expires seven days after the
  invitation is **issued**. Acceptance no longer starts the clock, accepting
  late does not extend it, and a daily backend worker deletes the due views and
  groups. The Hub's pending-access notice still said "Access starts when you
  accept", which was a promise the platform no longer keeps and would have cost
  a recipient days they thought they had.
- The notice now reads "Your seven-day access period started when this
  invitation was issued. Accept it before it expires; accepting later does not
  extend the end date." The unconfirmed-invitation variant carries the same
  policy. Both live in `INVITATION_ACCESS_WINDOW_NOTE` and
  `UNCONFIRMED_INVITATION_NOTE`, stated once and covered by tests, including an
  explicit guard against the retired wording returning.
- No date is displayed, deliberately. The end date is in the private registry,
  which the browser must never read, and the invitation response carries no
  timestamp this Hub would trust as policy. A date rendered from a guess is
  worse than none, because a recipient would plan around it.
- No code change was needed to handle expiry itself, and none was made. Expiry
  reaches the Hub exactly as revocation already did — the item stops resolving —
  so nothing here calculates, counts down or enforces a deadline. Tests now
  guard that: no bundle or view carries a field shaped like one.
- Everything the feature rests on is unchanged: Community-only login,
  group-first discovery, acceptance on the user's own token over POST, strict
  response and membership validation, legacy-group behaviour, V1/V2/V3 bundles,
  no registry access from the browser, and no management functionality.
- Tests: 55 cases.

## 2026-09-07 - Accept the documented invitation response, and wait for the membership

- ArcGIS names the invitation `id` in its Accept Invitation response, not
  `invitationId`. The Hub was comparing a field the documented response never
  carries, so a returned invitation ID went unchecked. It now matches on `id`;
  `invitationId` is tolerated as an undocumented alias and checked when present,
  never required. A mismatched `id` is refused.
- A new group membership can take a moment to appear on `/community/self`, and
  reporting a failure for an acceptance that actually worked would send the user
  to ArcGIS to redo something already done. Membership confirmation now retries
  on a fixed, bounded schedule — 250 ms, 500 ms, 750 ms, four reads over at most
  a second and a half — before giving up. The access-change event still waits
  for ArcGIS to say the user is in the group; nothing is assumed from the delay.
- `/community/self` must name the signed-in user. A response naming somebody
  else, or naming nobody at all, is refused immediately rather than retried: an
  authenticated call always identifies its caller, so an unidentified answer is
  malformed, and waiting cannot make it trustworthy.
- Tests: 49 cases. The delay is injected, so the retry schedule and its bound
  are asserted without any real waiting.

## 2026-09-07 - Invitation acceptance states its method and proves its result

- ArcGIS accepts the invitation operation over POST only. `requestProtected`
  never exposed a method and inherited one from the request library, so the call
  was correct by accident rather than by intent. The provider now states
  `httpMethod` explicitly and takes a per-call `method` option, and the accept
  call passes `POST`. **POST remains the default for every existing caller,
  which is what they already sent** — `@esri/arcgis-rest-request` has always
  defaulted to POST. Making GET the default would have changed every
  authenticated request and, worse, moved the token into the query string, since
  the SDK encodes parameters into the URL for GET.
- Acceptance is no longer inferred from the absence of an error. The
  access-change event is raised only when `success` is exactly `true`, nothing
  ArcGIS echoed back contradicts the invitation that was sent (invitation ID,
  group ID, username), and the resulting membership can then be read back from
  `/community/self`. A missing, malformed or mismatched response leaves the
  notice standing and points the user at ArcGIS.
- The membership read-back is what confirms the group and the user, rather than
  requiring ArcGIS to echo fields the documented response may omit. A genuine
  but sparse `{"success": true}` is accepted only because the membership exists;
  a hollow one is not accepted at all.
- Tests: 45 cases. New coverage proves POST is sent, that acceptance could not
  have used GET against a method-gated endpoint, and that missing, false,
  non-object, mismatched and membership-contradicted responses are all rejected
  with no access-change event.

## 2026-09-07 - Every surface opens the product page, and three contrast/target fixes

From `docs/design_review_2026-09-07.md`, recommendations 2, 3, 5 and 6.

**Four surfaces stopped bypassing the product page.** The homepage "Latest
evidence" strip, `/hazard-impact-assessments`, the monitoring product library
and the `/flood-services` assessment list all linked straight to ArcGIS, so
none of their products offered a citation, a licence, a PDF preview, other
language editions, or the Hub's "no longer published" page when an item leaves
the group - and for the roughly half of the group that is an uploaded file with
no `url`, the link was the ArcGIS item-page detour recorded in the 2026-09-04
addendum.

The switch could not be unconditional. `fetchCurrentCatalogProduct` resolves an
item through the content group and requires the exact
`Catalog role/Discoverable product` category, so a card without it would have
rendered "no longer published" for something that is in fact published.
Measured against the live group on 2026-09-07: 122 of 125 hazard impact
assessments carry the role, as do all 240 publicly tagged monitoring products;
the three exceptions are ArcGIS applications - one Dashboard and two Web
Experiences - for which the external URL is the destination rather than a
detour. A new `itemHubLink` in `src/services/countries.ts` makes that decision
once, and `itemDestination` now has exactly one caller.

Verified anonymously: 19 of 20 visible dossiers, 12 of 12 homepage strip links,
22 of 22 monitoring rows and 5 of 6 flood assessments now open `/catalog/:id`;
the exceptions are the applications above. Four sampled dossier ids were
checked against the same group query the product page runs, and two were opened
end to end and rendered a full product page with a citation.

**PDF zoom now zooms.** The control set the pdf.js scale while the canvas
carried `max-width: 100%`, so it enlarged the backing store and never the
rendered page: measured at 1440 px, 125 % drew a 1200 px canvas displayed at
1006 px and 200 % drew a 1920 px canvas displayed at the same 1006 px - a
sharper image at identical size and four times the render cost, for the only
reader the control exists for. Zoom is now a multiple of the page's fitted
width, so 100 % means "fits the frame" at any viewport and anything above it
magnifies and scrolls inside the frame. Measured after: 1440 px 100 % = 1006 px
and 200 % = 2012 px; 375 px 100 % = 273 px and 200 % = 546 px, with the frame
scrolling and no page-level horizontal overflow at either width. Backing store
is capped at 4096 px per edge so a tail-case page at 300 % on a high-density
phone degrades in density rather than failing to allocate.

**Filter controls cleared the 24 px target minimum** (WCAG 2.2 AA SC 2.5.8).
A fixed 64 px label with a 24 px caption above it left each `<select>`
291 x 19 px on `/catalog` at 375 px - the six controls that are the whole
filtering interface of the largest surface on the site. The label is now a
column that grows and the control takes the rest of it, so the visible frame is
unchanged: 291 x 26 px at 375 px and 148 x 26 px at 1440 px, on `/catalog` and
`/countries/:iso3` alike. The catalogue search field, previously 182 x 18 px,
got the same floor. The first attempt scoped the rule too broadly and put a
border and a 64 px floor on the search box's visually-hidden `<label>`; the
selectors are now direct-child only.

Cost, stated plainly: taller controls make a taller bar. The mobile filter bar
grew from 522 px to 575 px and the first product card moved from y=1397 to
y=1450. Collapsing the bar behind a "Filters" disclosure with active-filter
chips - the other half of recommendation 5 - is still open and is what actually
fixes that.

**The data-generation flags cleared contrast** (WCAG 1.4.3). "Current standard"
and "Archived" were both orange `#f58320` at 11 px on the card's `#f4f9f8`
ground: 2.42:1 against a required 4.5:1, on the label that decides which
questionnaire generation a reader uses - and the shared colour meant the flag
distinguished nothing, while AGENTS.md reserves orange for urgency. Now deep
blue at 9.20:1 for the current generation and neutral grey at 5.88:1 for the
archived ones, at 12 px. The guide card's caption moved from `#cfe4f1` to
`#dceef8`, 4.36:1 to 4.80:1. `/data` now returns no contrast failure at any
size, as `/`, `/catalog` and `/hazard-impact-assessments` already did.

Changed: `src/services/countries.ts`, `src/components/LatestEvidenceBanner.tsx`,
`src/components/MonitoringProducts.tsx`, `src/components/PdfPreview.tsx`,
`src/pages/HazardImpactAssessments.tsx`, `src/pages/FloodServices.tsx`,
`src/pages/DataAccess.tsx`, `src/catalog-product.css`, `src/catalog.css`,
`src/data-access.css`, `src/fao-adaptation.css`.

Verification: `npm run build` and `npx tsc -b --force` pass; `npm test` runs 38
tests in 2 files, all passing. Anonymous browser checks at 375, 768 and 1440 px
on `/`, `/catalog`, `/countries/ner`, `/data`, `/hazard-impact-assessments`,
`/flood-services`, `/monitoring-system` and a PDF product page: no console
errors beyond the dev-server HMR socket, and `document.body.scrollWidth` equal
to `documentElement.clientWidth` on every route and width.

Not done, and still open from the same review: the duplicate tab stop per card,
the mobile filter disclosure, and the one Mozambique flood Dashboard that has
neither a catalog role nor a `url` and therefore still resolves to an ArcGIS
item page - that one is an editorial fix, not a code fix.

## 2026-09-07 - Grant discovery through group membership, and the invitation gap

- Temporary-grant discovery now starts from the group memberships the signed-in
  identity actually holds: only groups tagged exactly
  `DIEM restricted microdata grant` are read, and only items tagged exactly
  `DIEM restricted microdata` are kept. The global tag search still runs, but as
  a supplement whose results are merged and deduplicated, not as the path the
  feature depends on. A group-path failure is reported; a search-path failure is
  not. `GrantDiscovery.source` records which path found the items, so the live
  cross-organization test can tell whether search contributes anything.
- Item metadata is validated rather than read: an unsupported `schemaVersion`,
  a component the questionnaire version never produces, or a managed block with
  no survey scope now drops the item instead of displaying it with a guessed
  scope.
- A recipient who has been approved but has not accepted their ArcGIS invitation
  holds nothing and previously saw nothing. The header notice band now shows a
  pending-access notification, read from that user's own ArcGIS invitations. When
  the group is confirmed by exact tag it can be accepted in place, on the user's
  own token, through the documented per-user accept operation; when the group
  cannot be read before joining it, the notice says an invitation is pending and
  links to ArcGIS notifications rather than inferring a grant from a title. After
  acceptance the `/data` grants section re-runs discovery in the same visit.
- The explorer names which V3 component is open and states that its counterpart
  covers the same households and joins only on `survey_id + hh_id`.
- Community-only sign-in is now enforced by an exported, tested
  `assertCommunityAccount`. There is still one portal, one OAuth application and
  no FAO organizational login.
- `npm test` covers 38 cases across grant discovery and invitations, all against
  mocked ArcGIS responses. No live ArcGIS change was made.

## 2026-09-04 - Shorter homepage provenance line

- The "DIEM in numbers" footnote no longer names or links the monitoring
  statistics service, and no longer says evidence figures are read from the DIEM
  Hub content group. It keeps the period the monitoring totals cover, the latest
  publication date, the date the fixed country figure was verified, and that the
  evidence figures are live.

## 2026-09-04 - Product hero legibility, and no empty overview

- The product type on the blue hero was FAO blue on deep blue, a contrast of
  1.7:1 - present but effectively unreadable. It now uses the light tint the
  homepage catalogue band already uses on the same ground, at 6.2:1.
- "Opens the authoritative resource in a new tab" is now "Opens the resource in
  a new tab".
- A product with no description shows no overview at all, rather than a heading
  over a line explaining that there is nothing to read. Most of the catalogue
  carries no description, so that apology was often the largest block on the
  page. Language editions moved out of the overview into their own section, so
  they survive a product that has none.
- The citation keeps its grey block and its wide layout in both cases: after the
  overview where there is one, directly under the details band where there is
  not.
- Verified at 1200 px on a product with a full description and one with none.

## 2026-09-04 - Product details run across the page

- Product details and the citation move out of the right-hand rail into a band
  under the hero and a wide block under the overview. Most products carry no
  description - the overview is a line, or a photo credit - so a 910-pixel rail
  stood beside a 127-pixel column of text, wasting the space and pushing the
  citation below the fold. The page is about 500 pixels shorter for it.
- A citation no longer breaks out of its frame. A persistent openknowledge or
  DOI link is 60 to 90 unbroken characters, which a 290-pixel rail could not
  hold; the block is now the width of the page and wraps anywhere in the string.
- Evidence pathway in the details band reads its label, so a product shows
  "Agricultural calendar" here as it does on its card.
- Verified at 1200 and 390 px: no horizontal overflow, the citation text stays
  inside its box, and the details band collapses to one column on a phone.

## 2026-09-04 - EVE gets its own citation, and citations get a durable link

- EVE products cite **FAO DIEM - Events Visualization in Emergencies (EVE)**.
  EVE is a service with its own brand, not a hazard-impact product that happens
  to concern floods, so it is matched on product type before the pathway is
  consulted, and the brand is not translated: it is a name.
- A citation now carries the durable address where the product has one. A DOI or
  an FAO Open Knowledge handle outlives this catalogue - deprecated items are
  being removed from the content group as the Hub is built - so a reference
  should carry it rather than a Hub link that may not resolve in five years. 402
  products carry a publisher URL; the rest cite their Hub product page, which is
  the only stable address they have.
- A citation states the round when the product's own title does not, taken from
  a sibling edition. "DIEM-Monitoring, Niger" without a round describes fourteen
  documents, and a French edition titled without its number is the same round as
  the English one it is grouped with.
- The licence sits beside the download action, where a reuser needs it, rather
  than in the citation string. A recognized Creative Commons statement is shown
  as its name and linked - CC BY 4.0, CC BY-NC-SA 3.0 IGO and the other IGO
  variants the group actually uses - and anything else is offered as the
  publisher wrote it behind a disclosure. A product with no licence recorded
  says nothing rather than implying one.
- Verified on a monitoring brief, a hazard impact assessment, an EVE flood
  report and a French edition. The browser check also caught a `<details>`
  inside a `<p>`, which React reports as a hydration error; the wrapper is a
  `<div>`.

## 2026-09-04 - Product citations in three languages

- Product pages carry the three reference forms DIEM publishes, in English,
  French and Spanish, following the guide's wording: the series name and its
  translated form, the city in the citation's own language, and the bracketed
  access verb. The page opens on the product's own language where that is one of
  the three, so the common case is a copy without a choice.
- The citation now identifies the product rather than the collection. The
  previous line read "Food and Agriculture Organization of the United Nations.
  (n.d.). <title>. DIEM Hub. ArcGIS item <id>." - undated, unresolvable, and
  quoting an ArcGIS identifier a reader cannot follow. It now carries the
  catalogue year, the product title, the series it belongs to, and a link to the
  product page rather than to the Hub's front door.
- The series is derived from the product's evidence pathway: regular monitoring
  and agricultural calendars cite DIEM-Monitoring [DIEM-Suivi] /
  [DIEM-Monitoreo], hazard impact cites DIEM-Impact, research and analysis cites
  DIEM-Research and Analysis. A product with no pathway cites the Hub alone
  rather than inventing a series for it.
- The access date is filled in at render time instead of left as the guide's
  "[Cited date]" placeholder, which is the part people forget to replace.
- Verified in the browser across a monitoring brief, a hazard impact assessment
  and a French edition: correct series per pathway, correct default language,
  and dates formatted for each language by `Intl`.

## 2026-09-04 - Agricultural calendar everywhere it is read

- The pathway stored as `Seasonal calendar` now reads "Agricultural calendar"
  on every surface a reader sees it: the catalogue tabs, the pathway select, the
  results line and the country page filter, as well as the card chips changed
  earlier. The stored value is unchanged, so `?pathway=Seasonal+calendar` still
  resolves and the content-group category is untouched. The `Crop calendar`
  product type is a different axis and keeps its name.

## 2026-09-04 - Discovery metadata, and 217 kB off every route

- The publication matrix moves directly above the country directory, and says
  it scrolls: the container is focusable and labelled so a keyboard user is not
  stranded at the fourteenth of 54 rows, scrollbars are forced visible because
  the platform's overlay bars fade away, and the intro line names the row count.
- Every route now sets its own description, canonical URL and social preview
  tags, not only its title. Fourteen routes previously shared one description
  and no canonical, so a crawler saw a single page and every shared link
  previewed identically - on a site whose purpose is making evidence findable.
  Canonical URLs drop the query string, since `?country=NER&page=3` is a view of
  the catalogue rather than a page of its own.
- Product pages carry `schema.org/CreativeWork` naming the publisher, the
  catalogue date, the language, the format and the stable item id; the catalogue
  declares itself a `DataCatalog`, country pages a `CollectionPage` about a
  country, and the homepage a `WebSite` published by FAO.
- Canonical URLs use the published origin rather than the serving one, so a link
  shared from a preview deployment still points at the live site, and country
  canonicals are built from the resolved country rather than the path as typed:
  `/countries/NER` and `/countries/ner` are one page, and the pseudo-country
  keeps its `cross-country` slug.
- Replaced Bootstrap with Bootstrap Reboot. The full framework was 233 kB of a
  511 kB render-blocking stylesheet, and the FAO theme carries its own compiled
  `.btn`, `.card`, `.row` and `.container`, so what sat underneath it was
  normalization and nothing else. The bundle falls to 294 kB, 75 kB to 48 kB
  over the wire.
- Verified by measurement, not by eye: 20 computed properties on every element
  of five routes, before and against the change. The first pass found 411
  differences on the homepage alone, all of them `line-height`, which Reboot
  does set and the theme does not restate; the footer's legal row lost
  `.list-inline`, and the pagination lost `list-style: none` from Bootstrap's
  own `.pagination` component. With those three restored the diff is **0 of
  481 elements on the homepage, 0 of 3,066 on countries, 0 of 649 on the
  catalogue, 0 of 315 on data access and 0 of 333 on flood services**.

## 2026-09-04 - Matrix grouping, reader-facing copy, calendar label

- Cards print "Agricultural calendar" for the pathway stored as
  `Seasonal calendar`. The stored value is a content-group category that travels
  in shared URLs, so only the printed label changes; the catalogue facet still
  reads and filters on the stored name.
- A product that declares no language now shows no language row at all, instead
  of announcing "Language not recorded" to a reader who cannot act on it. 102 of
  766 products are in that state, so the row was appearing often and saying
  nothing useful. Editions and single known languages are unchanged.
- The coverage matrix is titled "Country publication matrix", and its
  explanation of how the counts are derived is gone; what remains says how to
  use it. The same was trimmed from the round timeline.
- Dropped the `DIEM EVE` column from the matrix: it is a superseded tag holding
  one product, against six under `EVE flood reports`, and two adjacent columns
  invited a comparison between a live tag and a retired one.
- Household monitoring columns - Country Briefs, Key Findings Presentations,
  Questionnaires, Photo gallery - now sit together under one tint, so the survey
  cycle reads as a block. Assessment and other products keep the neutral ground
  until their own grouping is decided.
- Verified: `npm run build` passes; the label, the omitted language row, the new
  column order, the tint and the removed column were checked in the browser.

## 2026-09-04 - Coverage matrix and a language badge on every card

- Country pages were reordered, not changed: flood services, then the
  monitoring system, then the round timeline, then the product tiles, then the
  resource library.
- A round cell holding more than one product now asks which one. It opened the
  first silently before; it now expands a panel under the grid listing each
  product with its language, and each row links to its own product page. Single
  products still open in one click. The panel sits below the grid rather than
  over the cell because the grid scrolls horizontally in its own container,
  which would clip a popover at exactly the rounds a reader has to scroll to.
- `/countries` carries a coverage matrix: 54 countries against ten product
  types, every figure a link into the catalogue with that country and product
  type already applied, an empty cell meaning nothing of that kind is
  published. Learning this previously meant opening 54 country pages. It
  follows the region filter, and the header row, the country column and the
  totals row all stay put while the grid scrolls.
- Matrix counts are product families, not records, so a figure agrees with the
  catalogue when the reader follows it - verified: Afghanistan Country Briefs
  reads 9 and the filtered catalogue reports 9 products found. The totals row
  states how many countries have any of a type rather than summing the column,
  because a product published for three countries would otherwise be counted
  three times and disagree with the catalogue.
- Every catalogue and country card now states its language, not only the ones
  with more than one edition. A single-language product, a product whose other
  editions failed to group, and a product whose language was never recorded all
  looked identical before. A lone edition is stated rather than linked, since
  the link would return to the card the reader is already on, and a record with
  no language reads "Language not recorded" in a dashed chip.
- This immediately surfaces records the tagging misses: "Mali - DIEM-Suivi -
  Moyens d'existence agricoles des menages deplaces internes, avril 2026" is a
  French document with no language tag, no title marker the parser recognizes
  and no language category, so it now says so on its card instead of looking
  like every English product around it.
- Verified: `npm run build` passes; the matrix, its links, the chooser panel and
  all four badge states were checked in the browser, and neither grid pushes the
  page sideways.

## 2026-09-04 - Public dataset inventory and the round timeline

- `/data` now lists every collection it holds while signed out, by questionnaire
  generation: aggregated survey themes, microdata tables, reference boundaries
  and documentation, with counts. The page previously showed no dataset at all
  to an anonymous visitor, who was asked to create an account to find out
  whether the account was worth creating. Every value shown is metadata already
  declared in `protectedData.ts` - never a record, a preview or a download - so
  the access boundary is unchanged and what an account opens still depends on
  the permissions attached to it. Collections published with reference records
  rather than real survey data say so in the public list, because listing them
  without that would advertise test data as available.
- Country pages carry a coverage grid: rounds across, product types down, so a
  gap in a row reads as "round 6 has no brief" at a glance. A list of 40
  near-identical cards can state what exists but never what is missing, which is
  the question a country analyst arrives with. Niger shows it immediately - no
  Country Brief for rounds 2 and 4, no questionnaire for round 2.
- Round numbers are parsed from titles, because the content group holds no round
  field. Only products whose title states a round appear in the grid; the rest
  are counted in a line above it rather than dropped, since an unparsed title
  would otherwise render as a false gap. A country with fewer than two parsed
  rounds gets no grid, because one column implies a series where there is none.
  A cell with several products links to the first and shows the count; the grid
  scrolls inside its own container, so fourteen rounds never push the page
  sideways.
- Verified: `npm run build` passes; the inventory renders for all three
  generations with the V3 reference-record note, and the Niger and Somalia grids
  were checked in the browser with no horizontal page overflow.

## 2026-09-04 - Design review lenses 2, 6 and 7

- Every in-app route change now returns the reader to the top of the page. A
  client-side navigation keeps the scroll position, so following a link from
  halfway down one page landed the next page mid-document; only the product page
  handled it, which is why the fault kept reappearing elsewhere. Query-string
  changes are left alone, so filters and pagination keep their own targeted
  scroll to the results heading.
- Homepage pathway cards state what is behind them - "54 countries, 735
  products", "232 survey rounds across 42 countries", "122 hazard impact
  assessments" - instead of inviting the reader to explore, and the paragraph
  that re-listed the four card titles directly above the four cards is gone.
  Country evidence leads, being the entry point a first-time visitor needs and
  the only one of the four that opens a real index. Each sentence is written to
  read correctly before its count arrives, because the three figures come from
  three services at three moments.
- The card footer is pinned to the bottom of the card rather than held by a
  shared min-height, so the Explore affordance sits at one height whatever the
  live counts do to the line count.
- "DIEM in numbers" now says where its figures come from: the monitoring
  statistics service is named and linked, and the period is stated.
- The catalogue states when it last read the content group. `fetchedAt` was
  captured on every load and rendered nowhere, so a count that changed between
  two visits had no explanation; the group changes daily and the catalogue is
  held in sessionStorage for fifteen minutes.
- Renamed the catalogue's "Pillar" facet to "Evidence pathway", which is the
  term already used on product, country and filter surfaces. "Pillar" is
  institutional vocabulary implying an approved programme structure, while these
  are content-group categories. Shared links carrying the old
  `No pillar assigned` value still resolve.
- Products with no product type in the record now read "Type not recorded"
  rather than "Unclassified", which read as a verdict on the product instead of
  a statement about the record. The stored sentinel is unchanged and is now
  referenced through one exported constant.
- Navigation dropdowns announce their state. They opened on `:hover` and
  `:focus-within` with `aria-haspopup` and no `aria-expanded`, so a screen
  reader was told a menu existed but never that it had opened, and Escape did
  nothing. Open state now lives in React, Escape closes and returns focus to the
  trigger, and the `:focus-within` rule had to go with it - it held the menu
  visibly open after Escape, because Escape puts focus back inside it.
- The header derives the active section from the route instead of taking it as a
  prop from each of the twenty page components. The 404 had nothing to declare,
  passed "home", and told the reader they were on the homepage; an unmapped path
  now highlights nothing.
- Dropped three unused Google Fonts `@import`s from the vendored FAO theme:
  Montserrat and Noto Sans JP have no `font-family` rule in the theme at all,
  and Cairo is reached only through `html[lang=ar|fa|sf]`, which this
  English-only Hub never sets. Each was a serial round trip before first paint,
  from inside a render-blocking stylesheet. Stripped by a Vite plugin rather
  than in the file, so the theme stays a byte-exact vendor snapshot and an
  upgrade is trimmed the same way.
- Verified: `npm run build` passes; live counts, the read-at line, the renamed
  facet, the legacy filter value, the new badge, Escape-to-close and the 404's
  empty nav state were all checked in the browser, and the four Explore
  affordances measured to a single height.
- Not done: the 495 kB render-blocking `index.css` still bundles Bootstrap, the
  FAO theme and six page stylesheets. Splitting it means moving page CSS into
  the lazy route chunks, which changes cascade order against
  `fao-adaptation.css`; that needs its own pass with visual checks per route.

## 2026-09-04 - Membership-checked catalogue product pages

- Added stable `/catalog/:id` product pages with title, summary, sanitized full
  description, format, catalogue date, countries, evidence pathway, ArcGIS item
  ID, language editions and a copyable citation.
- Product routes perform a fresh targeted search against the authoritative Hub
  content group and require the discoverable-product category. Withdrawn,
  unshared or demoted items now fail on the Hub with a clear unavailable state
  instead of sending readers to a bare ArcGIS 403 response.
- Uploaded PDF, Excel, PowerPoint, image, shapefile and CSV products expose the
  direct ArcGIS file endpoint after that check. Publisher URLs and ArcGIS
  applications retain their authoritative destinations, with action labels
  that make the click behaviour explicit.
- Catalogue cards, product search suggestions, country resource cards and
  country editorial highlights now use the internal product route in the same
  tab, removing the ArcGIS detour and duplicate new-tab navigation.
- Product navigation resets to the top of the new route. Product details omit
  the internal publisher account, expose cleaned content-group categories but
  not catalogue-role controls, and direct readers without a description to the
  resource itself. Cards with no useful summary now leave it out and let long
  country names use the available footer width instead of truncating them.
- Added an opt-in PDF.js preview below the product details. It lazy-loads the
  authoritative ArcGIS file only after the reader requests it, renders one page
  at a time with paging and zoom controls, can be hidden again, and keeps direct
  View PDF links visible if loading or rendering fails. A native iframe was
  rejected after the live endpoint confirmed `X-Frame-Options: SAMEORIGIN`;
  ArcGIS permits the cross-origin byte-range requests used by PDF.js.
- Made Preview PDF, rather than the ArcGIS file URL, the primary PDF action in
  the product hero. The preview opens and scrolls into view; every external PDF
  action is now accurately labelled Download PDF because ArcGIS serves the file
  with `Content-Disposition: attachment`.
- Verified `npm run build`, a live public PDF route and direct `/data` action,
  citation copying, and the unavailable-product state in the local browser.

## 2026-09-04 - Dataset explorer: stable maps and safe IDLE password entry

- Added ready-to-uncomment country and country/round filter examples to both
  generated bulk scripts, and linked every dataset explorer to the current
  administrative reference boundaries for ADM-code joins.
- Changed microdata card artwork to a contained, left-aligned thumbnail so the
  V1/V2 images are shown without being enlarged and heavily cropped.
- Kept the Leaflet dataset map mounted while extent queries run, preventing the
  load/unmount/refit loop after pan and zoom.
- Made geometry previews ignore stale ArcGIS `displayField` metadata that does
  not exist in the live layer schema, restoring the administrative-boundary map.
- Made generated Python bulk-download scripts use a masked password dialog in
  IDLE while retaining `getpass` in a real terminal.
- Documented why File Geodatabase remains unavailable until the Phase 2 export
  service rather than presenting a download route the current Hub API rejects.

## 2026-09-04 - Audit: where a product click goes

Documentation only; recorded as an addendum in
`docs/design_review_2026-09-03.md`.

- Measured what a card click actually opens. Of 991 records, 503 are uploaded
  files whose click lands on an ArcGIS item page rather than the document -
  about half the catalogue. 402 carry an external url and already go to the
  real destination; 86 are ArcGIS apps for which the item page is correct.
- Confirmed `/sharing/rest/content/items/<id>/data` serves the file itself with
  the right content type and original filename, so a direct link is available.
- Recorded four options with effort, and corrected two claims made when the
  question was first answered: the file-size objection to an in-Hub preview was
  a generalisation from one 6.6 MB outlier when the median PDF is 1.29 MB, and
  the iframe feasibility test that appeared to pass had run against a 403 error
  page, so whether ArcGIS permits framing is still unverified.
- Noted that the content group shrank from 991 to 913 items during the session
  and that the item prompting the question was withdrawn mid-session. A direct
  file link therefore needs a Hub-side failure path, and the fifteen-minute
  session cache means a stale card is a normal state to design for. Whether the
  group change was expected needs confirming with the content owners.

## 2026-09-04 - Dataset explorer: map extent loading, download scope, cross-tab session

- The map now loads geometry for the current extent rather than a fixed 250
  features for the whole filter. Zooming into a crowded area spends the same
  rendering budget on a smaller area, so features appear progressively instead
  of the map showing the same arbitrary sample at every zoom. A hint says so
  when what is drawn is a sample, and the map reframes only when the filter
  changes, never on a pan.
- The download panel states what a file will contain: the filtered record
  count, or that no filters are applied and the file is the whole dataset.
- Bulk Python/R scripts authenticate with the community username and password,
  prompted for at run time, instead of a pasted token. A token expires within
  the hour, so a long extraction could die halfway through and the user had to
  find the token first; nothing sensitive is written into the script file.
  Enterprise-SSO accounts cannot use this exchange and still need a token.
- Dataset cards show the ArcGIS item thumbnail when the item has a distinctive
  one. Portal defaults are suppressed, and the image is fetched with the token
  in a header so it never appears in a URL.
- A tab opened after sign-in adopts the session from a tab already open,
  over a same-origin `BroadcastChannel`, instead of landing on the sign-in
  gate. The token stays out of `localStorage` and cookies, so this adds no new
  place it is persisted; sign-out is announced on the same channel.

## 2026-09-04 - Dataset explorer: downloads, filter value lists, API links

- Removed the item-`/data` API link. Hosted feature services carry no uploaded
  data file, so `/sharing/rest/content/items/{id}/data?f=json` returned an
  empty body for every explorer dataset. The row now offers the item-metadata
  endpoint, which is what a scripter actually wants there.
- Excel is now written in the browser instead of requested from the DIEM Hub
  export generator, which cannot produce it. That generator serves only csv,
  shapefile, geojson and kml, so Excel, File Geodatabase, GeoPackage and SQLite
  were buttons that could never succeed -- and on a non-spatial table Excel was
  the only button shown. The three remaining unsupported formats are withdrawn
  until Phase 2 owns generation. `write-excel-file` loads as a lazy chunk, so
  the library is fetched only when a user asks for a workbook.
- Filter values are a dropdown wherever the attribute offers a bounded list,
  taken from a coded-value domain where one exists and otherwise from an
  unfiltered `returnDistinctValues` query capped at 500 options. The server
  does the distinct, so the cost does not grow with table size; higher-cardinality
  attributes fall back to the text input they had before.
- Over the 20,000-record limit the download panel now explains why the limit
  exists and lists the three routes that have no limit, rather than only saying
  a filter is required.

## 2026-09-03 - Design review phase 2: readability, colour and orange

- Put a readability floor under the type scale. 241 declarations sat between
  8 px and 11 px; two tokens replace the four sizes plus four sub-floor rem
  values, and nothing renders below 11 px.
- Consolidated the palette. 467 distinct hex values clustered into 131
  perceptually distinguishable colours, so 336 were invisible duplicates;
  they now collapse to their cluster's most-used member, and six with a real
  role are named as tokens. Distinct hexes fall to 166.
- Corrected the grey text ramp rather than only deduplicating it: three of its
  five steps failed WCAG AA on white, at 4.17, 3.84 and 2.91 to one. Two steps
  replace them at 6.91 and 5.88. Grey text failing 4.5:1 falls from 292
  instances to zero; the 35 that remain are brand orange or a light accent on
  blue, which is a decision about the brand colour.
- Reserved orange for urgency, per AGENTS.md. It had become the general accent:
  every section eyebrow, the decorative rails, the ISO code and arrow on all 54
  country cards. Elements rendering orange text fall from 90 to a handful of
  status markers. This also cleared a pre-existing 2.58:1 eyebrow.
- Fixed the catalogue search cell, which had no frame and read as loose text on
  the filter bar, and replaced its "paste an item ID" placeholder.

## 2026-09-03 - Item id search, and the type-ahead on the catalogue

- Item ids are indexed and a complete id is treated as a lookup rather than as
  words to search for. A bare id, an ArcGIS item URL, a REST URL and an
  uppercase id all resolve to the product; a variant's id finds its family; a
  partial id still matches through the scored path. `/catalog?q=<id>` is
  shareable.
- The catalogue's plain search input is replaced by the homepage search
  component, so a query means the same thing on both surfaces. A `variant` prop
  separates the behaviours: `hero` navigates away, `inline` is owned by the
  page, so typing drives `?q=` and narrows the grid live, a country suggestion
  applies that filter in place, and the "see all results" row is dropped.

## 2026-09-03 - Design review phase 1: six quick wins

Six independent changes drawn from the visual-craft, generated-copy and
functionality lenses of `docs/design_review_2026-09-03.md`, each committed
separately.

- Every route sets its own page title. All fourteen were previously "DIEM Hub
  3.0 | Data in Emergencies" in the tab, in history, in a bookmark and in a
  shared link. Country and dataset pages hold the title back until their
  subject resolves.
- The catalogue states what it holds instead of announcing itself four times.
  One heading replaces two, and the subtitle carries the live product and
  country counts and names the content group. The filter bar moves from roughly
  700 px down the page to 456 px.
- The homepage portfolio carousel is replaced by a plain catalogue band. Two of
  its three slides were inert "Coming soon" panels and the first used a
  generated illustration among field photography. DIEM-Research and DIEM-Risk
  are dropped rather than advertised as absent.
- The footer gained three columns of site navigation above the FAO legal row;
  it previously offered only ways off the site.
- Turning a catalogue or country page returns the reader to the results
  heading. This needed the scroll to run after paint, because scroll anchoring
  undoes it in the click handler.
- The `DM Sans` and `Source Serif 4` declarations are removed. No webfont is
  loaded anywhere in the application, so neither ever rendered; the change is a
  pure deletion with the reasoning recorded in `src/styles.css`.

## 2026-09-03 - Restore card thumbnails and apply design review item 10

- Restored the thumbnail on every card that has one, reversing the part of item
  7 that hid shared images. The round or edition is kept as a small chip over
  the image, shown only where the thumbnail is a shared country basemap or an
  ArcGIS default and so cannot separate one product in a series from the next.
  The full-panel fallback now appears only for the items with no thumbnail at
  all.
- Added a skip link as the first focusable element on every page. It is
  off-screen until focused, and resolves its target at click time because most
  page components do not give their `main` an id. Tab stops before the
  catalogue search box drop from 19 to 2 (WCAG 2.4.1 Bypass Blocks).
- Replaced the per-card language `nav` with a labelled list. Each card was
  adding a navigation landmark, so a screen reader's landmark menu listed
  "Available languages for ..." once per card instead of the page's real
  regions; landmarks on a filtered catalogue page fall from 6 to 3. The chips
  render identically.
- The image half of item 10 was withdrawn after measurement: card and hub-area
  image containers set a fixed height, so missing intrinsic dimensions caused no
  layout shift.

## 2026-09-03 - Apply design review items 5 to 8

- Pillar tab counts are now computed within every other active filter, so a
  filtered view no longer advertises catalogue-wide totals beside a zero result.
  Added a `No pillar assigned` tab and select option, which makes the counts
  reconcile with the total for the first time; a tab whose count is zero is
  disabled rather than hidden.
- Dropped card summaries that only restate the title, which was most of the
  catalogue, and replaced the "Open this resource to view its complete
  description and metadata" filler with "No description in the catalogue
  record."
- Card thumbnails are now shown only when the image file distinguishes one
  product from another; 862 of 991 items share a thumbnail name such as a
  per-country basemap or an ArcGIS default. The rest render a plate carrying
  the round or edition parsed from the title, on the existing pathway-coloured
  ground, so a page of one country's briefs is scannable. Homepage card
  selection no longer requires a thumbnail.
- Cached the normalized content group in `sessionStorage` for 15 minutes with a
  background refresh: a cold load takes about 5 s and 11 paged requests, a
  cached load 21 ms with identical counts. Only the typed contract is persisted,
  which took the entry from 1855 kB to 706 kB. ArcGIS remains authoritative and
  every load still revalidates.
- Replaced the catalogue's blocking spinner with the live filter bar and a
  skeleton grid matching a page of results.

## 2026-09-03 - Apply design review items 1 to 4

- Stopped publishing demo country highlights: `fetchPublishedEditorial` drops
  `is_demo` rows, so the placeholder prose describing the curation layout, and
  its "Demo curation" badge, no longer reach public country pages. Every
  published highlight row is currently a demo, so the "In evidence" band is
  absent until editors publish reviewed highlights.
- Replaced `modified` with `created` wherever a date was presented to readers.
  Cards read "Added <date>", the facet is "Year added" and now spans 2021-2026
  instead of collapsing to 2026, sort reads "Recently added" / "Oldest first"
  over a new `ProductFamily.latestCreated`, the homepage section is "Recently
  added to the catalogue", and the banner's "New" badge tracks catalogue entry.
  `modified` is retained only where an update date is meant. Existing `newest`
  and `oldest` sort links keep working.
- Separated the two country figures that previously contradicted each other:
  "Countries surveyed" (42, monitoring system) sits in the monitoring tier and
  "Countries with evidence" (live, currently 54) in the evidence tier, with a
  footnote dating the fixed figure and attributing the live ones.
- Added Catalogue to the desktop primary navigation, which previously had no
  link to `/catalog` at all, and rebuilt the mobile menu to mirror the desktop
  structure, including the Data access and Survey explorer destinations that
  were unreachable on mobile.

## 2026-09-03 - Record the public-launch design and product review

- Added `docs/design_review_2026-09-03.md`: an anonymous review of the running
  application at 1440, 768 and 390 px across the homepage, catalogue, country
  explorer, country detail, data workspace and 404 routes, in loading, empty,
  filtered and error states.
- Recorded ten prioritised changes, findings across visual craft, generated-copy
  tells, information architecture, functionality gaps, proposed additions, web
  practice and trust, plus an explicit do-not-do list.
- Confirmed against the live content group that two records carry an incorrect
  `DIEM-LANGUAGE:French` tag, that the homepage country figure is a hardcoded
  constant disagreeing with the live country explorer, and that `Source Serif 4`
  and `DM Sans` are declared but never loaded.
- Documentation only; no application behavior changed.

## 2026-09-03 - Replace photo-gallery StoryMap wrappers

- Created and published a protected, authoritative ArcGIS catalogue for photo
  gallery metadata, then locked its public service to read-only access.
- Migrated the five supplied legacy StoryMaps to canonical FAO emergencies
  Flickr albums with reviewed titles, countries, dates, thumbnails and credits.
- Added ten further supplied Flickr albums directly to the same catalogue,
  bringing the initial public gallery collection to fifteen records.
- Added eleven further reviewed Flickr albums, including DIEM Monitoring and
  DIEM-Impact work from 2022–23, bringing the public collection to 26 records.
- Added a native `/photo-galleries` page with responsive cards, country
  filtering, loading/error/empty states and resilient external images.
- Added Photo galleries to the About DIEM desktop and mobile menus; legacy
  StoryMaps are no longer part of the Hub discovery path.

## 2026-09-03 - Add the About DIEM section

- Replaced the single Contact header choice with an About DIEM menu that groups
  What is DIEM? above Contact us on desktop and mobile navigation.
- Added a public programme overview explaining DIEM's purpose, evidence cycle
  and principal Hub pathways, with the introductory and DIEM-user-story videos.
- Marked the household, flood and risk data-explorer proposal as accomplished:
  household data is downloadable through the Hub, while EVE provides flood and
  Exposure Model risk downloads documented on the Hub's Flood services page.
- Added the newsletter invitation and account-creation route for updates about
  assessments, datasets, initiatives and events, completing the proposed
  About/impact/video/newsletter area.

## 2026-09-03 - Distinguish country evidence pathways

- Added URL-backed country filtering for Regular monitoring, Hazard impact,
  Research & analysis and Seasonal calendar, while preserving the existing
  product-type facet.
- Added accessible text labels reinforced by Bootstrap icons and restrained FAO
  palette accents on country product cards; color is never the only signal.
- Derived pathways from controlled `DIEM pillars` categories, using the
  explicit `Product types/Crop calendar` assignment for Seasonal calendar and
  no title/tag inference.
- Marked the proposed four-part analytical product grouping as accomplished.

## 2026-09-03 - Link EVE-active countries to their Overview

- Added a lightweight, cached lookup against the authoritative EVE ADM0 master
  catalog, with dynamic table resolution and no geometry or dekad payloads.
- Country pages now show a direct EVE Overview action only when their normalized
  ISO3 code occurs in that live catalog. The optional lookup fails independently
  from country evidence and household-monitoring coverage.
- Documented that EVE catalog membership means regular-monitoring coverage, not
  confirmation that the latest global dekad has arrived.
- Marked country links to household, flood and risk explorers as accomplished:
  EVE Overview includes both regular flood monitoring and the embedded flood
  Exposure Model risk pathway.

## 2026-09-03 - Consolidate Hub principles and operating model

- Expanded `docs/hub_concepts.md` into the single reference for the Hub's
  purpose, operating model, public-visibility and authorization boundaries,
  editorial ownership, data-quality limits and roadmap status.
- Added a practical review test for future features and editorial workflows.

## 2026-09-02 - Document Hub concepts and editorial scope

- Added a concise overview of the Hub's data model, sections, discovery
  functions and editor-controlled content.
- Mapped the proposed programme structure to accomplished, partial
  and not-yet-implemented functionality without treating planned sections as
  delivered.

## 2026-08-26 - Reframe the homepage around DIEM pathways

- Replaced the homepage full product grid with four static Hub-section cards
  for household monitoring, hazard impact assessments, flood services and
  country evidence, followed by a manual three-card carousel for the complete
  product catalog, DIEM-Research and DIEM-Risk. The two unpublished areas are
  visible but intentionally have no links.
- Routed flood discovery through `/flood-services` rather than linking to EVE
  or the retired Floodex application directly from the homepage.
- Added the dedicated `/catalog` route with URL-preserved search, content/theme/year
  filters, sorting, pagination, retry, empty states and authoritative source links.
- Kept the moving Latest evidence strip, linked it to the new catalog, and added
  a compact evidence-in-focus selection rather than repeating the full collection.
- Made homepage search open the catalog with its query and added a responsive,
  toggle-based mobile navigation menu that includes Products.
- Delayed featured campaigns until visitors reach the evidence-in-focus section
  and reduced the campaign footprint on small screens.
- Expanded Recently published across DIEM from three oversized cards to eight
  compact cards, using a four-column desktop grid and tighter image, copy and
  spacing proportions while retaining responsive layouts.
- Compacted the dedicated catalog into a four-column desktop grid with 16
  products per page, shorter imagery and two-line title/summary limits. Removed
  the redundant View resource link because the card image and title already
  open the same authoritative destination; distinct language links remain.
- Added compact FAO flag marks to catalog cards and a URL-backed Country
  filter. Both use publisher-managed `Countries` group categories and the
  shared country normalization contract rather than title inference.
- Added country flags to household-monitoring product groups and aligned
  country-page resource cards with the catalogue's denser four-column layout,
  including compact flags and removal of the redundant open-resource action.

## 2026-08-26 - Preserve link contrast across interactive states

- Corrected the shared FAO hover treatment so links remain visible on dark-blue
  panels and filled blue/orange actions, including the Countries cross-country
  strip, homepage hero, programme CTAs, editorial panels, protected-data cards
  and campaign popup.
- Kept corporate footer links dark on hover and keyboard focus against the
  footer's light background.

## 2026-08-25 - Restructure flood services around the consolidated EVE 2.0

- Rebuilt `/flood-services` around one platform, one reference and one decision
  product, replacing the previous four-application presentation.
- Retired the standalone Floodex link and both ArcGIS attachment-viewer
  field-reporting links; those capabilities now live inside EVE 2.0 as its
  Exposure Model and Field Data modes.
- Repointed EVE 2.0 to `https://diem-eve.apps.fao.org/`.
- Added a four-step evidence pathway and a grouped EVE capability presentation
  covering all eight modes under Observe, Contextualize, Anticipate, Verify and
  Deliver, marking Field Data restricted and Exposure Model country-conditional.
- Added a VISTA section describing the seasonal reference behind EVE's
  exceptional-flood separation, with the public Earth Engine comparison explorer
  and the VISTA product bucket browser.
- Added a catalog-driven flood impact assessment list that reuses
  `fetchImpactAssessmentCatalog` and filters on the reviewed `Shock types/Flood`
  category, so the page carries no second discovery contract.
- Replaced the internal-applications section with a single access block routing
  DIEM Community requests to the public Survey123 form, noting that the same
  approval covers the Hub's contributor surfaces.
- Added four interface figures captured on 2026-08-25 and stored in
  `src/assets/eve/`: the EVE Overview for Mozambique (first dekad February
  2026) as a full-width anchor, the Exposure model and Field Data views inset
  within their capability groups, and the VISTA comparison explorer inside the
  dark reference section. All are lazy-loaded with explicit dimensions and
  descriptive alt text; browser chrome was cropped from the Overview capture
  and the Google Earth Engine shell header from the VISTA capture.
- Extended the capability-group model with an optional `figure`, so a mode
  screenshot is a data change rather than a layout change.
- Added a third VISTA card linking the published user guide at
  `https://diem.fao.org/vista/user_guide.html`, verified live before wiring.
- Added the VISTA consortium inside the VISTA section, on a white panel so the
  eight marks sit on a light ground within the deep-blue band. The consortium is
  scoped to VISTA alone: FAO and the European Commission's Joint Research Centre
  coordinate, with NOAA, RWTH Aachen University, the Dartmouth Flood Observatory,
  Columbia Climate School, WFP and Google contributing. Other flood-service
  components reuse open data such as the JRC RP20 scenario without that being a
  partnership, so no page-wide partnership claim is made.
- Added seven partner marks to `src/assets/partners/`, trimmed of surrounding
  whitespace and normalized to 120px tall for retina; the existing FAO SVG is
  reused. Emblem marks (NOAA, DFO, WFP) render taller than wordmarks so the row
  reads as optically even.
- Audited the finished page and fixed what the audit found: the renamed dark
  section had fallen out of the `fao-adaptation.css` dark-context selector
  lists, leaving its kicker at 1.73:1 on deep blue; a lone capability shrank to
  one auto-fit track whenever its group also carried a figure; and eight muted
  or accent colours failed WCAG AA. All page text now meets AA.
- Replaced the dead `.field-services` entry in both dark-context lists with
  `.flood-reference`, and darkened `.programme-section-heading > p` from
  `#6b7c82` to `#5d7077`, which also lifts the monitoring and contact pages.
- Renamed the homepage `floodex` programme slide to a flood-exposure slide and
  refreshed the EVE slide copy; removed the flood-intro, flood-services,
  field-services and field-contact-link styles that no longer had markup.

## 2026-08-25 - Retire the separate Countries content group

- Switched country discovery to the authoritative DIEM Hub content group and
  its reviewed Countries, Product types, Catalog role and Geographic scope
  categories.
- Added and verified the final `COD` and `LBY` country assignments without
  removing any existing Hub category.
- Limited country cards to exact Discoverable product assignments, derived the
  cross-country route from Multi-country scope, and removed the obsolete
  orphan-sharing workflow.
- Updated country-editorial provisioning to seed countries and highlights from
  discoverable Hub products rather than the former Countries group.

## 2026-08-25 - Household surveys navigation and release-board copy

- Renamed the first Household Surveys menu option to Surveys catalogue and
  clarified that it provides access to surveys and products.
- Renamed the release board to Incoming and published surveys and clarified
  that country briefs and other products are added when they become available.

## 2026-08-24 - Production monitoring embed

- Switched the Hub's default embedded Monitoring application from the Firebase
  review origin to `https://diem-monitoring.apps.fao.org/` while retaining an
  explicit environment override for review-origin testing.

## 2026-08-24 - Guarded catalog category review and application

- Expanded the whole-catalog categorization script with separate audit,
  local-review preparation and explicit application modes.
- Added Excel override fields for additive paths, catalog role and unified
  product type, while keeping existing Hub category paths immutable.
- Added stale-audit detection, exact approved-count and pilot limits, managed
  branch/schema validation, dated local backups, bounded batches and exact
  group-scoped read-back verification.
- Documented the conflict, proposal, catalog-role and product-taxonomy review
  workflow and kept all authenticated review/backup CSVs out of the public
  repository.
- Added conservative multilingual product-family proposals using explicit
  family tags, normalized language-marked titles, or matching country/product
  series/round evidence; all inferred relationships require editorial approval.
- Provisioned and verified the reviewed Catalog role and Product types schema
  branches, then assigned and group-scoped verified all 996 approved additive
  item-category decisions; 88 editor-excluded rows remained unchanged.
- Added live preflight, explicit pilot allowlisting and interrupted-run
  reconciliation while retaining audit-only defaults and exact preservation
  checks.
- Applied and group-scoped verified the 39 reviewed multilingual families (78
  variants) using exact family and reviewed-language tags while preserving all
  existing item tags.
- Collapsed tagged translations into one product across homepage and country
  discovery counts, search, filters, sorting, pagination and cards, with direct
  English, French and Spanish variant links.

## 2026-08-24 - Homepage caption and dark-panel contrast

- Removed the anonymous "Sourced live from the DIEM content platform" caption
  below the homepage search field while preserving the signed-in session status.
- Replaced orange text with a high-contrast light-orange variant on dark-blue
  panels, including the homepage principles, country headers and selected
  product filters.

## 2026-08-20 - Additive Hub catalog category audit

- Added an audit-only full-catalog categorization script that compares the Hub
  and legacy Countries groups and generates an editor review CSV without any
  ArcGIS write capability.
- Made existing Hub category paths immutable in every proposal, limited
  automatic additions to empty branches, and surfaced country/scope conflicts
  rather than replacing established assignments.
- Added catalog-role and unified-product-type suggestions as review evidence;
  these proposed taxonomy branches are not provisioned or assigned by the
  audit script.

## 2026-08-20 - Timeline completeness

- The hazard-impact timeline now previews up to three assessments for every
  matching year and provides a per-year action to reveal the complete year,
  preventing preview cards from being mistaken for the full annual collection.

## 2026-08-10 - Household monitoring product library

- Added a Hub-group-gated household monitoring product library below the
  arrival and departure board, grouped by the authoritative country and survey
  round relationships in the monitoring service.
- Added search and controlled country, product type, year and language filters;
  interactive charts remain available from the release board but are not a
  product category or library filter.
- Added a `Monitoring products` group-category branch and a guarded ArcGIS Pro
  categorization script that writes a review CSV, preserves unrelated category
  assignments, applies in batches and verifies group-scoped readback.
- Changed the schema script to an additive-only merge: it copies the live
  impact-assessment schema unchanged and appends `Monitoring products` plus
  only the missing monitoring-country leaves (`KHM`, `PSE`); a conflicting
  branch stops the script without writing.
- Excluded exact `Impact Assessment` tag matches from the monitoring library
  when legacy monitoring links conflict with the product's published identity.
- Added Contributor-aware product visibility using the existing stable group
  capability: public/non-Contributor sessions see published-round products;
  Contributors also see current incoming-round links and categorized unlinked
  resources. The public arrival/departure board remains unchanged.

## 2026-08-09 - Impact-assessment taxonomy and contrast repair

- Added a controlled ArcGIS group-category schema covering countries, shock
  types, content roles, geographic scope, languages and the four DIEM pillars.
- Added guarded ArcGIS Pro scripts to create the schema, infer categories for
  exact `Impact Assessment` tag matches, apply assignments in batches and
  verify them through the group-scoped search endpoint.
- Categorized and verified 141 impact-assessment items and recorded the final
  assignments, confidence and review notes in
  `impact_assessment_category_review.csv`.
- Corrected FAO-theme heading and label contrast across the Hub's dark surfaces.
- Added the header-accessible Hazard Impact Assessments page: a live Living
  Shock Atlas, latest-assessments editorial row, category filters, assessment
  dossiers and evidence timeline backed by the Hub content group.
- Switched shared Hub inventory pagination to the group-scoped ArcGIS endpoint
  so public pages receive the group's category assignments reliably.
- Exempted the Living Shock Atlas from the legacy global icon-SVG sizing rule,
  restoring the world geometry at its intended responsive width.

## 2026-08-01 - FAO Design System 3.6.8 adaptation

- Added the supplied FAO Design System reference package under
  `.agents/skills/fao-design-system` and integrated its official theme and
  approved English three-line logo as application assets.
- Added the Bootstrap 5 and Bootstrap Icons peer dependencies required by the
  FAO theme, and standardized the public Hub on Open Sans, FAO Blue, caption
  blue, restrained orange, square controls, flatter surfaces and conventional
  public-subsite spacing.
- Rebuilt the header and footer around the corporate FAO patterns, including a
  direct FAO home link, accessible mobile navigation, all six required policy
  links and a current-year copyright.
- Retained the auto-scrolling Latest evidence ticker, programme carousel and
  animated count-up metrics as deliberate modern interaction patterns within
  the more institutional FAO visual frame.
- Reduced gradients, decorative geometry, oversized display typography,
  shadows and hover lifts across homepage, country and data-access surfaces
  while preserving ArcGIS catalog, authentication, filter, map and resource
  behavior.

## 2026-07-28 - Household Surveys navigation

- Replaced the primary Monitoring link with a Household Surveys dropdown
  offering Monitoring System and Household Survey Explorer.
- Moved the arrival and departure board off the homepage and onto the new
  `/monitoring-system` page, preceded by a prominent Explorer invitation.
- Preserved `/monitoring` as the full-screen embedded Explorer so existing
  country, round, theme, URL-state and authentication handoffs remain intact.

## 2026-07-28 - DIEM in numbers and the Hub-group visibility rule

- Replaced the catalog stats strip and the Resources by format bar chart with a
  two-tier DIEM in numbers card: the monitoring operation (surveyed households,
  surveys, countries covered) above evidence published (hazard impact
  assessments, public resources), dated "Since June 2020".
- Consumed the previously orphaned `fetchMonitoringStatistics` pipeline, which
  already read the legacy homepage statistics table without any caller.
- Dropped "content formats" and "themes represented": both counted taxonomy
  values rather than programme results. Provinces covered is not reproduced
  because the statistics table no longer carries the field.
- Named the product family "Hazard impact assessments" everywhere on the Hub,
  since "impact" alone does not say impact of what.
- Counted hazard impact assessments from the already-loaded catalog, so the
  card adds one request in total, for the live monitoring figures only.
- Established the Hub-group visibility rule: a product outside the Hub content
  group is never shown. The country catalog now subtracts Countries-group items
  missing from the Hub group, reported as `diagnostics.outsideHubGroup`.
- Added `scripts/share-orphans-to-hub-group.ps1` to close the curation gap; it
  found eight legitimate products (EVE flood analyses, monitoring briefs, a
  questionnaire and reports) that the rule would otherwise hide.
- Held the countries-covered figure as a documented constant rather than a
  live distinct-value query, because it changes only when the programme starts
  monitoring a new country.
- Kept the card resilient: each tier fails independently, figures reveal once on
  scroll with a fallback so they never rest at zero, and animation is skipped
  under `prefers-reduced-motion` or in a hidden tab.

## 2026-07-28 - Arrival and departure board

- Restored the survey release list on the homepage as the arrival and departure
  board: household monitoring rounds ordered by arrival, above At a glance.
- Consumed the previously orphaned `fetchSurveyReleases` pipeline, which had
  survived the monitoring embed without any component rendering it.
- Presented the rounds as a split-flap terminal display with a live UTC board
  clock, staggered flap reveal, and Arrivals/Departures/Full board views with
  live counts, progressive row loading, and per-round product links including
  country briefs where the layer supplies them.
- Kept the display accessible: real table semantics, AA contrast on every board
  colour, and no motion under `prefers-reduced-motion`.
- Added Show all rounds beside Show more rounds, opening the board full screen
  with every round, a pinned bezel and column header, and Back to home plus
  Escape as the way out.
- Replaced the legacy Explore survey dashboard link with a thematic-area
  chooser that deep links into the embedded monitoring application at
  `/monitoring?iso=&round=&theme=`.
- Resolved offered thematic areas the way the monitoring application resolves
  them: native V2 rounds are probed against the same public V2 microdata and
  histogram layers, older rounds fall back to the per-theme legacy dashboards
  recorded on the survey row, and fisheries is never offered for legacy rounds.

## 2026-07-27 - Cross-repository web and authentication context

- Documented the Hub/Monitoring source and Firebase repositories, review and
  production origins, manual-deploy boundary, and embedded ArcGIS credential
  handoff in the authoritative authentication and publishing context.

## 2026-07-27

- Added the guarded source-only synchronization workflow for the FAO Firebase
  deployment repository, excluding AI/agent context and internal materials.
- Pinned the transitive `react-router` dependency to the Dependabot-patched
  8.3.0 release through the npm override contract.

## 2026-07-26

- Added a catalog-derived Latest evidence strip for current Impact assessment
  and Country brief items, including pause, mobile and reduced-motion behaviour.
- Added a manual, responsive Explore DIEM programme carousel without replacing
  the homepage's search-led hero.
- Rebuilt the legacy campaign iframe as a native dwell-and-scroll-triggered
  popup with stable-campaign dismissal recurrence and a legacy ArcGIS fallback.
- Added staging/production promotion channels, an ArcGIS Pro provisioning
  script, separate read-only view contract and editor runbook.
- Added one human-facing editor guide covering country introductions, country
  highlights, popup campaigns, programme slides, latest evidence and catalog
  metadata.
- Corrected the legacy popup compatibility reader to discover ArcGIS table
  `20` dynamically and moved its scroll trigger to the post-hero statistics.
- Added editor-managed country introductions and highlighted evidence above the
  country-page Evidence collection.
- Added safe optional HTML rendering, modern country-image panels, and
  responsive curated-resource cards.
- Provisioned a private two-table ArcGIS Online editorial source shared with the
  DIEM editor group and a public query-only view for the website.
- Seeded 55 country profiles from the legacy Hub country layer and 73
  deterministic demonstration highlights from recent country catalog items.
- Added the repeatable ArcGIS Pro provisioning script and editor runbook.
- Replaced enlarged 140×41 legacy thumbnails with the full 920×275
  `picture.jpg` attachments and redesigned the country narrative as a
  proportional banner followed by a readable editorial panel.
- Renamed the highlighted-resource section to **In evidence** and added optional
  plain-text or safe-HTML introductions above each curated card.
- Expanded the runbook with a non-technical editor quick guide and a
  Draft/Published review recommendation.
- Added a responsive Household monitoring panel to covered country pages,
  backed by an efficient ISO-filtered public-round query.
- Added latest-round and trends deep links into the Monitoring application,
  while retaining its anonymous validated/non-outdated visibility rules.
- Refined the panel copy to **Household monitoring system in {country}** and
  removed instructional public-access wording.
- Made Trends, Anomaly Detection, aggregated-data, and household-microdata
  actions conditional on the same ArcGIS access groups used by the Monitoring
  application.
- Expanded the country hero's Latest update calculation to include published
  editorial edits and newly published monitoring rounds as well as catalog
  resource modifications.

## 2026-07-26 - Live monitoring URL bridge

- Added versioned, origin-validated URL-state synchronization between the Hub `/monitoring` route and the embedded monitoring application without iframe reloads.
- Kept standalone monitoring query/hash links independent and made the monitoring deployment URL configurable with `VITE_MONITORING_DASHBOARD_URL`.
- Documented the shared embed contract, verification matrix, and smooth Hub/monitoring domain-transition procedure.

## 2026-07-19 - Unified monitoring survey pipeline

- Replaced the monitoring page's forthcoming-dashboard placeholder with a live, merged survey release feed sourced from the public `OER_Monitoring_System_View` ArcGIS layer.
- Preserved the legacy upcoming/published record rules, expected-publication estimate, exclusions, and established survey explorer/country brief links.
- Added search, status filters, live counts, progressive loading, responsive timeline cards, clear loading/error/empty states, and links for available survey products.
- Archived the supplied ArcGIS Dashboards definition as `docs/legacy/arcgis-dashboard-survey-release-lists.json` for reference.

## 2026-07-19

- Added public household-monitoring, flood-services and contact routes, with navigation and responsive layouts.
- Monitoring progress figures are read live from the public ArcGIS statistics table; the not-yet-hosted dashboard is explicitly marked as forthcoming.
- Added direct public access to EVE 2.0 and Floodex, clear internal-access labeling for Madagascar and Mozambique field-reporting applications, and the ArcGIS contact form.

## 2026-07-17

- Restored country world and profile-map rendering by excluding those SVGs from the global icon dimensions.
- Added image-based ISO flags to country-directory cards and changed the country explorer search to live product-title results.
- Kept local OAuth redirects pinned to the registered `https://localhost:5173/oauth-callback.html` callback during development.

## 2026-07-17

- Hardened browser CSV and GeoJSON exports against silent ArcGIS pagination truncation; CSV now opens accented text reliably in Excel.
- Implemented the documented asynchronous ArcGIS Hub v1 packaged-download flow inside the authentication boundary, including same-origin token handling, polling, error-response detection and file-signature validation.
- Stabilized authentication request callbacks to avoid unrelated protected-data refreshes when UI error state changes.
- Made text `contains` filters treat `%` and `_` as literal user input instead of unintended SQL wildcards.
- Added a dedicated not-found route instead of sending unknown URLs to the country explorer.

All notable documentation and implementation changes. Most recent entry first.

## 2026-08-25 - Programme hero photography

- Replaced the hazard-impact hero's mutable ArcGIS item thumbnail with a locally bundled photograph of the 2024 Zambian drought.
- Replaced the Cross-country analysis page's abstract global mark with a locally bundled NASA satellite image of Cyclone Freddy approaching Madagascar.
- Added a locally bundled Bangladesh flood photograph to the Flood Services hero, retaining a FAO deep-blue overlay for accessible text contrast.
- Kept both image imports inside the Vite asset pipeline so their URLs are generated correctly for local development and deployed builds.
- Renamed the homepage catalog navigation entry to **Home** in both desktop and mobile headers.

## Current State

- Status: public catalog, country explorer, protected data workspace, and DIEM community authentication implemented
- Active branch/workflow: `main`, map/export improvements pending review
- In progress: end-to-end community-account acceptance test; see `docs/handoff.md`

## Lessons Learned

- 2026-07-16: ArcGIS polygon outer rings use the opposite winding direction from GeoJSON; conversion must reverse and group rings before D3 projection or the map renders the polygon complement.
- 2026-07-16: The current Hub publishes packaged downloads through `/api/download/v1/items/{itemId}/{format}`; the new frontend can bridge to it with the active identity while keeping direct CSV/GeoJSON queries local.
- 2026-07-16: The project deliberately defers the DIEM-owned asynchronous export service to Phase 2. The initial static portal retains a 20,000-feature browser-export limit and treats legacy Hub package generation as transitional.
- 2026-07-16: Every Phase 1 portal format is now gated at 20,000 matching records; country/round fields are prioritized and generated Python/R scripts support larger authenticated API extraction.
- 2026-07-16: The dataset preview now uses an interactive Leaflet/ArcGIS light-gray basemap with feature inspection, extent reset and a live Hub-style metadata stack.
- 2026-07-16: Corrected Leaflet layer ordering and excluded its renderer SVG from the global icon rule; DIEM geometry now retains its full map canvas and draws above reference tiles.
- 2026-07-16: The supplied microdata, aggregated, guide and boundary items reject anonymous metadata requests, so the data page must authenticate before inventory loading and preserve ArcGIS item/group authorization.
- 2026-07-16: Large or heterogeneous ArcGIS datasets should initially use the authoritative item download workflow; native browser exports require service-by-service capability and size validation.
- 2026-07-16: Protected feature services can power an internal explorer after ArcGIS has authorized the item; schema-driven filters and bounded browser exports avoid duplicating data or exposing credentials.

- 2026-07-16: Group-specific category assignments are returned by `/content/groups/{groupId}/search`; global search is insufficient for the country experience.
- 2026-07-16: Observed country assignments can be ahead of the group category schema, so the directory must derive from item assignments and normalize defensively.
- 2026-07-16: Generalized world geometry omits some small island states; the searchable directory must remain the complete navigation surface.

- 2026-07-16: The new OAuth application's organization-specific authorize screen already provides community account creation, so Hub 3.0 does not need to reuse or modify the current Hub client ID.
- 2026-07-16: Vite 8 requires Node 20.19 or newer; this repository pins Vite 6 for compatibility with the available Node 20.18 runtime.
- 2026-07-16: The public content group contains more than 1,000 records and requires pagination; exact totals must be derived live.
- 2026-07-16: Titles, tags, summaries, and thumbnails are not uniformly populated, so UI classification and fallbacks must remain defensive.
- 2026-07-16: Title prefixes are too inconsistent for a defensible country count; the overview uses an exact content-format count instead.

## 2026-07-16 - codex - DIEM community authentication

- Added ArcGIS authorization-code OAuth with PKCE using independent client ID `7ZnjQhVHwjuYi1FM`.
- Added strict enabled-user validation against community organization `D5aXW6TZFpeM2wke`.
- Added sign-in, community account creation, same-tab session restoration, sign-out, and error states.
- Added an HTTPS localhost callback and documented redirect/cutover safeguards.

## 2026-07-16 - codex - Protected DIEM data workspace

- Added a login-only `/data` route with an informative anonymous gate.
- Added protected microdata, aggregated datasets, multilingual guides, boundaries, metadata, API/tooling, citation and licensing sections.
- Added item-level ArcGIS permission checks and access-request states without exposing the identity manager or tokens to page components.
- Added responsive layouts down to 320px and documented the access and download contracts.

## 2026-07-16 - codex - Internal dataset explorer

- Replaced protected dataset actions that opened ArcGIS Online with internal `/data/:datasetId` explore routes.
- Added live feature-service map previews, table previews, safe attribute filters, matching counts and token-free API links.
- Added bounded authenticated CSV and GeoJSON exports so users can download current filtered data from within Hub 3.0.
- Corrected ArcGIS polygon winding and added a wide reference map with selection, zoom, reset and clearer feature context.
- Activated authenticated Excel, Shapefile, KML/KMZ, File Geodatabase, GeoPackage and SQLite requests through the existing DIEM Hub generator.

## 2026-07-16 - codex - Country explorer

- Added routed country discovery over the live 970-item DIEM country group.
- Added a projected world map, region filters, ISO3/name search, and a complete 54-country directory.
- Added country and cross-country profiles with product, query, year, sort, pagination, and shareable URL state.
- Added defensive group-category normalization and documented the publisher contract and SPA hosting requirement.

## 2026-07-16 - codex - Public catalog foundation

- Created the Tier M React, TypeScript, and Vite project.
- Added the live paginated ArcGIS Online catalog service.
- Added overview statistics, format visualization, search, filters, sorting, cards, and responsive states.
- Added focused project, architecture, service, workflow, journey, and agent-context documentation.
## 2026-07-24 - Embedded monitoring dashboard

- Made the live DIEM monitoring dashboard the core of `/monitoring`, while preserving the Hub URL and adding a new-tab fallback.
- Expanded the site footer with the requested FAO legacy navigation links and copyright line.
- Added a runtime monitoring-link contract so dashboard visualization URLs round-trip through `/monitoring` without hard-coded production addresses.
# 2026-08-10

- Added a same-origin Household Survey Explorer action to each linked monitoring survey header. The action preselects the survey country and round while leaving thematic-area selection to the Explorer landing step.

# 2026-09-03 - Data access restructured around questionnaire generations

- Replaced the `/data` "current versus archive" binary with an explicit
  questionnaire-generation model. `REFERENCE_GENERATION` in
  `src/services/protectedData.ts` names the generation shown first; older
  generations render as collapsed archives carrying their own datasets and their
  own field descriptions and codebooks.
- Placed V3 in the reference slot. Its Phase 5 services are published but hold
  simulated round-99 records, so every V3 entry is marked `preview` and the UI
  says so on each card and above the section. Clear those flags when real survey
  data replaces the test load, and verify none survive into a production build.
- Implemented three access tiers: anonymous sees instructions, the access ladder,
  the generations and the microdata routes but no dataset metadata; community
  members see aggregated data, boundaries, documentation, tools and the full
  microdata licence with the request form beneath it; household-data group
  members additionally see the microdata datasets.
- Added a provisioning notice for the roughly ten minutes between account
  creation and automatic group assignment. Aggregated items restricted while
  `capabilities.aggregatedData` is false is a provisioning window, not a
  permission problem, and the previous generic copy told users who had done
  everything right that they lacked access they already had.
- Restored the microdata licence, which Hub 3.0 had lost entirely: confidentiality,
  research and statistical use only, no commercial requesters, no redissemination.
  Only the aggregated CC BY 4.0 licence was published before.
- Made FAM the stated default route for microdata, with its publication lag and
  the reason for it, and direct request the documented exception including its
  evaluation time, institutional-email condition and one-year renewable term.
- Added the public `/data/guide` route covering DIEM, the three generations, the
  access tiers, aggregated data, microdata, documentation, boundaries,
  methodology, the API, citation and both licence regimes. Retired the French and
  Spanish PDF guides; all guidance now lives in the site so the two cannot drift.
- Added `?country=ISO3&round=N` deep links to `/data/:datasetId`, resolved against
  the layer schema and mirrored back into the URL. This is the entry contract
  replacing the Monitoring dashboard's legacy
  `/datasets/<itemId>/explore?filters=<base64>` links; repointing
  `DATA_ACCESS_CONFIG.hubDatasetRoot` lives in the Monitoring repository.
- Documentation held on another portal now carries `staticLink` and is never
  resolved against ArcGIS, so a public cross-portal download can no longer
  present itself as a failed availability check.
- Verified: `npm run build` passes; anonymous `/data` and `/data/guide` render
  with no console errors and no horizontal overflow at 375, 768 and 1280 px. The
  authenticated tiers are unverified and need a real-account acceptance run.

# 2026-09-03 - OAuth redirect derived from the serving origin

- Removed the hardcoded `https://localhost:5173/oauth-callback.html` development
  redirect. The redirect URI is now derived from `window.location.origin` in
  development as well as production.
- Why it mattered: whenever the page was served from any other port, the popup
  landed on the hardcoded origin, which is cross-origin to its opener, and the
  ArcGIS SDK's `postMessage` handshake died with "Blocked a frame with origin
  ... from accessing a cross-origin frame" — an error that names no OAuth
  concept and sends the reader towards the identity provider instead of the
  port. Deriving the origin leaves an unregistered origin as the only failure
  mode, which ArcGIS reports plainly.
- Every development port in use must be registered as a redirect URL on the OAuth
  application. 5173 and 5174 are both registered; `127.0.0.1` is a distinct
  origin from `localhost` and would need its own entry.
- Changed microdata grant duration from one year to one week, renewable, in the
  workspace and the guide.

# 2026-09-03 - Data workspace presentation and access-state corrections

- Fixed a false provisioning alarm. The banner was derived from
  `capabilities.aggregatedData`, so an account that could plainly see its
  datasets was still told its privileges were activating. It now appears only
  when no aggregated dataset resolved as available at all - the condition that
  actually blocks someone - and its wording no longer asserts a cause it cannot
  know.
- Dataset cards now lead with the curated label rather than the live ArcGIS
  title. Infrastructure services are named for the pipeline that builds them
  (`diem_adm_repr_1_mview_noshape`), which is right there and unreadable here.
  The live title is kept as a subdued monospace source line, so the underlying
  service is never hidden. Long service names no longer overflow the card.
- Removed the duplicated eyebrow. For an aggregated dataset the thematic layer
  is the title again, so the eyebrow now carries the period, or the generation
  and its period where no period is set.
- Shortened the access chip so it stays on one line; the action control at the
  foot of the card carries the longer explanation.
- Aggregated and microdata grids now flow with `auto-fit`, so five thematic
  layers no longer leave an orphan card on a second row.
- Made the data access guide prominent on the anonymous page: a dedicated
  "Start here" band above the access ladder, and the hero link promoted to a
  secondary button. It was previously a plain text link and easy to miss.
- Changed the gate eyebrow to "DIEM Household Monitoring System Data".
- V3 documentation now states that field descriptions, the codebook and the
  detailed metadata are in production, published with the first V3 survey, and
  that older-generation documentation is for orientation only because the field
  set and codes have changed. Same note added to the guide.
- Added `STYLE_PREVIEW` in `src/pages/DataAccess.tsx`: a layout harness that
  renders the authenticated workspace with fabricated resolutions so styling can
  be reviewed without a session. It bypasses the access tiers, so it must stay
  false outside a local styling pass. It is false.
- Verified: `npm run build` passes; `/data` renders the anonymous gate with the
  tiers restored, and no horizontal overflow at 375, 768 and 1280 px. The
  authenticated layout was reviewed through the harness, not through a real
  session; the tier behaviour itself still needs a real-account run.

## Household survey hero photograph

`/monitoring-system` and `/data` (both the sign-in gate and the authenticated
workspace) now carry the DRC Ndjili market-gardens photograph behind their blue
band. The photograph was chosen for the '#DataInEmergencies' print on the two
field shirts, so the crop is pinned to it: both prints occupy the 41-60% band of
the master height, and `object-position: center ~50%` keeps that band inside the
visible window at every viewport - wide screens crop vertically around it,
narrow screens crop horizontally and both prints stay inside the retained
15-85% width. Change that percentage only against those numbers, delivered through `HeroImage` with the blue laid over it as a translucent
gradient. `HeroCredit` renders the attribution. The hero master is only
1,024 px wide - the largest size Flickr serves for this all-rights-reserved
photo - so `scripts/optimize_hero_images.mjs` now skips variant widths above a
master's own width instead of writing an upscale under a filename that claims a
width it does not have, and `HeroImage` picks the widest JPEG that was actually
generated.

## Country explorer and catalogue hero photographs

`/countries` carries the Daikundi face-to-face survey photograph (Afghanistan,
2023) and `/catalog` the Ndjili field-team photograph (DRC, 2025), both through
`HeroImage` with the existing blue band laid over as a translucent wash.

Each crop is pinned to what the photograph was chosen for, so
`object-position` is not free to be retuned by eye:

- `afghanistan-daikundi-survey-2023` - the two figures occupy 33-95% of the
  master height; `center 88%` keeps both and the terraced valley in frame.
- `drc-ndjili-field-team-2025` - the '#DataInEmergencies' shirt print sits at
  57-61% of the master height and 50-68% of its width. `.catalog-hero` is given
  a 440px min-height because object-fit cover is already at the minimum scale
  that fills the width, so vertical room is the only way to pull back far enough
  to show the market gardens and the riverside shelter. With `center 74%` the
  band then runs from the foreground subject's ear (0.40) to 0.86 of the master
  at desktop widths, with the print in the open space right of the heading.

`.countries-hero` keeps `overflow: visible` (its decorative ring deliberately
bleeds out), so the wash is on `::after` and the ring, copy and credit are
lifted above it rather than the section being clipped.

## Flood page renamed to /flood-analysis; hero credits removed

The flood page now lives at `/flood-analysis`, matching the "Flood analysis"
label already used in the header and footer. Every internal link - header,
mobile menu, footer, home area cards, About, and the three promotion
records in `hubPromotions.ts` - points at the new address, and the header's
active-section detection follows it.

`/flood-services` is kept as a redirect (`RenamedRoute` in `main.tsx`) rather
than removed: bookmarks, shared links and anything outside this repository
still land on the page, with their query string and fragment preserved.

The About hero is back to the Zambia drought photograph, and both it and the
flood hero no longer carry an on-image credit link. Both photographs are
CC BY 4.0 (Icem4k and Frameofashik, Wikimedia Commons), which requires
attribution somewhere reasonable; the site currently gives none for them.

## 2026-10-06 - Microdata inventory review fixes

- Stabilize overlapping grant source selection and sorted source fingerprints; select compatible V3 mandatory/optional sources together. Preserve completed parts across inventory refreshes and defer source-result replacement during checking/preparation.
- Throttle focus refreshes to 60 seconds, queue refreshes during active work, route every retry through fresh grant discovery, and check grants concurrently under the shared six-request limit.
- Restore a request-access introduction for members without microdata access; memoize collection dates, repair the collapsed reference anchor, and simplify accessible documentation disclosures. Aggregate-only SDMX metadata is intentionally omitted from microdata documentation.
- Add lifecycle regressions for preparation and parts during refresh, account/sign-out/test-mode transitions, throttling/deferred focus and retry, and compatible stable V3 source selection.

### 2026-10-06 — Failed grant refresh retention
Retain previous grant bundles when discovery fails, including the pending result, so grant-only users keep their inventory and prepared ZIPs. Successful discovery and session changes still remove obsolete access.

## 2026-11-27 - Public questionnaire guide

- Added the public /questionnaire-guide page and its final Household surveys
  desktop/mobile menu entry; no session or Contributor capability is required.
- Embedded mode passes diemEmbed=hub, hides the guide masthead and omits the
  Hub title/action bar. Standalone retains the guide's white FAO header.
- Added explicit accessible-heading clipping because Bootstrap Reboot does not
  provide visually-hidden. Live anonymous rendering exposed this final gap.
- Sixteen focused Hub tests, the Hub build and 1,084 guide checks pass.
  Monitoring source main ba64943 and deployment main 539cb3f8 retain the fix;
  Claude's newer review-only designer changes were preserved.

Deployment verification completed: Hub production run [46061147509](https://github.com/un-fao/fao-oer-diem-hub/actions/runs/46061147509)
published bfd7aaa4; Monitoring review sync run [46060904199](https://github.com/un-fao/fao-oer-diem-monitoring-app/actions/runs/46060904199)
published 539cb3f8. Both succeeded. Live anonymous Hub access, absent extra
headers, standalone masthead visibility, and 375/768/1024/1440 px layouts were
verified. Guide JS/CSS on Monitoring production and review match development
(ignoring whitespace); all seven Hub task files match deployment source.
Hub development source is committed/pushed as 53f0da9; Monitoring development
source is ba64943. Claude's unrelated edits were preserved. Hub review was not
deployed: automatic approval review requires explicit authorization for that
additional environment.
