# Supply Chain Excellence Policy

**Entity tags:** distribution, out_of_stock, EMEA, APAC, all brands

## Objectives
Minimize **out_of_stock_pct** while optimizing warehouse fill rates for **Budweiser**, **Corona**, **Stella Artois**, **Michelob Ultra**, and **Beck's**.

## Hierarchy
```
Region → Country → DC → Retail outlet
```
Supported regions: **North America**, **EMEA**, **LATAM**, **APAC**.

## Thresholds
| Metric | Green | Amber | Red |
|--------|-------|-------|-----|
| distribution_pct | ≥ 90 | 80–89 | < 80 |
| out_of_stock_pct | ≤ 2 | 2–4 | > 4 |

## Escalation
When **out_of_stock_pct** is Red for two consecutive quarters (e.g. **Q3 2024** and **Q4 2024**), trigger regional supply review.

## Data sources
Structured: `distribution_metrics` table. Unstructured: regional S&OP memos (this policy).

*Source: Operations GCC, document ID: OPS-SC-2023-12*
