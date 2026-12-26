# Scalable MF ranking configuration pilot

This branch is a safe design pilot. It does not change the production ranking scripts or their scheduled workflows.

## Fixed configuration structure

Every engine profile uses the same keys:
- `filters`: values applied to the existing source columns.
- `quality_filters`: shared eligibility thresholds.
- `weights`: momentum, quality and composite weights.
- `trend_bonus`: common trend adjustment.
- `column_map`: shared source-to-engine field mapping.
- `asset_class`: same structure for every engine; `source` selects the existing method and `rules` carries optional name-matching rules.
- `input_file` and `output_file`: run-specific file names.

The profile changes values, not the schema. This is the fixed exception contract intended to support future engines such as Index Mutual Funds.

## What the first comparison found

- Hybrid and Equity ranking scripts are effectively identical; the meaningful configuration difference is `cat_level_2` (Hybrid Scheme vs Equity Scheme).
- Other uses the same main scoring settings and filter structure, but its asset-class assignment currently uses scheme-name rules instead of the category column. This difference is represented explicitly in the same `asset_class` configuration field.
- The three repositories currently download the same input workbook using the same helper script.

## Index Mutual Funds

Do not activate an Index profile until we confirm the exact source-column value(s) from the integrated data. Index funds may be represented as a level-3 category rather than a separate level-2 scheme group. The same profile schema will be reused; only filter values and any required asset-class rule values should differ.

## Next implementation steps

1. Complete a full code comparison, including workbook output layout and edge cases.
2. Move the common ranking code into a shared core so there is only one scoring implementation.
3. Make the core load one profile by engine ID.
4. Keep each engine's output name and existing filters.
5. Run all three profiles against the same input and compare against current workbooks before switching production workflows.
6. Add Index and future engines by adding profiles, not copying the ranking script.

No production workflow or output has been changed by this pilot branch.
