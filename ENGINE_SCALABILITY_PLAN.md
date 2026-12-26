# Scalable mutual-fund ranking engine

## The rule
One shared Python engine contains calculations, scoring methodology, ranking, signals and workbook generation. Per-engine JSON profiles only select and interpret rows from the common input data and set the output destination. Scoring weights, quality thresholds and formulas stay in the shared engine.

## Adding engine number 4, 5 or 6
1. Copy engine_configs/index.template.json to a new file, e.g. engine_configs/debt.json.
2. Set enabled=true and update engine_id, display_name, input_file and output_file.
3. Set filters.include and filters.exclude using existing source columns and exact values from the input workbook. A filter value may be one value or a list.
4. Keep column_map aligned with the integrated data workbook.
5. Select asset_class.source: category_column or scheme_name_rules. If scheme_name_rules is selected, define ordered keyword rules in the same JSON file.
6. Run python scripts/run_all_engines.py. The runner automatically discovers every enabled *.json profile. Template files ending in .template.json are ignored.

For a single profile, run python scripts/run_engine.py --config engine_configs/debt.json.

Adding a new enabled JSON profile does not require copying the engine or changing the shared runner or workflow. A code change is needed only if a genuinely new calculation or a new type of data operation is required.

## Fixed JSON structure
Every profile uses the same fields: enabled, engine_id, display_name, input_file, output_file, filters, column_map and asset_class.
- filters.include: retain rows matching configured source columns.
- filters.exclude: remove rows matching configured source columns.
- column_map: point calculations to the input workbook columns.
- asset_class: choose category-based or scheme-name-rule-based grouping.

If a configured filter column is missing, the engine stops with a clear error rather than silently running the wrong selection. Duplicate engine IDs also stop the all-engine runner.

## Separation
JSON is for data selection and data interpretation. Mathematical methodology remains fixed in the shared engine. Changes to weights, scoring formulas, quality thresholds or ranking methodology are common-engine changes and must be tested across all profiles.

## Current comparison
- Hybrid and Equity scripts have the same scoring code and workbook structure; their principal difference is the scheme-category filter.
- Other uses the same scoring calculations but derives asset class from scheme-name keyword rules. The common runner preserves this using the same asset_class field.
- The existing repositories' download helpers still point to the older amfi-analytics-engine output URL. This needs alignment to the approved output location from the new data pipeline before production cutover.
- The Index profile is a disabled template until exact source category values are confirmed. No taxonomy has been guessed.

## Safety
This work is on scalable-engine-config-pilot. Existing production scripts, workflows, schedules and published ranking outputs are untouched. Before switching production, compare every output sheet and ranked row against the current three engines using the same input workbook.
