# Question 10

**Question:** How did Stella Artois revenue in EMEA change from Q4 2024 to Q1 2025?

- **Intent:** `temporal`
- **Sub-agents:** `structured`
- **Latency:** 10.11 ms
- **Validation score:** 1.0
- **Sources:** brand, region, quarter

**Suggested follow-ups:**
- How does Stella Artois distribution look in EMEA for Q3 2024?
- Show marketing ROI trend for Stella Artois in EMEA.
- What KPIs and tables are available?

## Answer

Based on internal FMCG data and documents:


**Structured data result**

```sql
SELECT brand, region, quarter, revenue_usd_m, volume_hl, market_share_pct FROM sales_performance WHERE brand = 'Stella Artois' AND region = 'EMEA' AND quarter = 'Q4 2024' AND quarter IN ('Q4 2024', 'Q1 2025') ORDER BY quarter
```

| brand | region | quarter | revenue_usd_m | volume_hl | market_share_pct |
| --- | --- | --- | --- | --- | --- |
| Stella Artois | EMEA | Q4 2024 | 965.04 | 27342 | 8.9 |


**Synthesis**: Combined structured metrics and policy documents for the same brands, regions, and quarters.
