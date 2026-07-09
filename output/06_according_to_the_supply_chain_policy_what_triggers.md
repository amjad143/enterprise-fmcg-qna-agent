# Question 6

**Question:** According to the supply chain policy, what triggers an escalation for out of stock?

- **Intent:** `unstructured`
- **Sub-agents:** `unstructured`
- **Latency:** 18.84 ms
- **Validation score:** 1.0
- **Sources:** supply_chain_policy, budweiser_brand_strategy_2024

**Suggested follow-ups:**
- What does the Corona playbook say about summer campaigns?
- What KPIs and tables are available?

## Answer

Based on internal FMCG data and documents:


**Document excerpts**

**Supply Chain Policy**
# Supply Chain Excellence Policy

**Entity tags:** distribution, out_of_stock, EMEA, APAC, all brands

## Objectives
Minimize **out_of_stock_pct** while optimizing warehouse fill rates for **Budweiser**, **Corona**, **Stella Artois**, **Michelob Ultra**, and **Beck's**.

## Hierarchy
```
Region → Country → DC → Retail outlet
```
Supported regions: **North America**, **EMEA**, **LATAM**, **APAC**.

---

**Supply Chain Policy**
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

---

**Budweiser Brand Strategy 2024**
## KPI focus
| KPI | 2024 target | Notes |
|-----|-------------|-------|
| revenue_usd_m | +4% YoY | Led by USA and Mexico |
| volume_hl | +3% YoY | 12-pack and draft |
| out_of_stock_pct | < 2.5% | Supply chain SLA |

## Regional notes
- **North America**: Michelob Ultra competes in light beer; Budweiser defends core lager.
- **EMEA**: Stella Artois leads premium; Budweiser scales in UK on-trade.

*Source: Brand Marketing — AB InBev GCC, document ID: BRD-BUD-2024-01*

**Sources**
- [Supply Chain Policy](supply_chain_policy) (score=0.52)
- [Supply Chain Policy](supply_chain_policy) (score=0.43)
- [Budweiser Brand Strategy 2024](budweiser_brand_strategy_2024) (score=0.17)


**Synthesis**: Combined structured metrics and policy documents for the same brands, regions, and quarters.
