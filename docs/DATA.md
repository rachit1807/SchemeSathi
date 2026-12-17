# Scheme content and source review

Scheme details and application windows change often. Before launch, verify each entry manually against [myScheme](https://www.myscheme.gov.in/), the [National Scholarship Portal](https://scholarships.gov.in/) or the relevant department or state portal. Use the actual review date in `last_verified`. For the seeded entries, it is the date the listed references were reviewed for the summary.

1. Add an English and Hindi name, summary, department, benefits, eligibility labels, document guidance, application steps and source note.
2. Check the program source and the actual destination used to apply. Use HTTPS and a `.gov.in` or `.nic.in` domain for both links.
3. Break rules into AND or OR groups using only registered profile fields. Make unmodeled requirements visible through a plain-language confirmation tied to the official guidelines.
4. Confirm the applicant deadline for the relevant cycle. A deadline of `null` means the current window needs to be checked. Use `always-open` only when the official source confirms it.
5. Prefer manual review and data from [Government Open Data](https://www.data.gov.in/) when the dataset terms allow reuse and clear attribution. Avoid bulk or frequent requests to application portals.

The seed generator combines the bilingual source files in `backend/app/scripts/` with the individually reviewed public programs. For scholarships, the sources recorded include MahaDBT individual descriptions and National Scholarship Portal specifications and applicant windows. The starter catalog grew to 100 entries. The `source_checks` rules expose program-specific conditions that require the applicant to read and confirm the official criteria, such as the qualifications of an institution or the permitted funding category.

Regenerate with `python -m app.scripts.build_seed` from `backend/`. Make seed changes in the source files. Keep database edits versioned through the administrator panel.

Run the validation and freshness commands from `backend/`. The ordinary validation checks the current seed for schema, categories, states, unique IDs and the official URL pattern. The launch command additionally checks total coverage and review dates.

```sh
python -m app.scripts.validate_dataset
python -m app.scripts.validate_dataset --launch
python -m app.scripts.stale_check
```
