# Question 5

**Question:** Compare Corona marketing ROI vs spend in LATAM across quarters

- **Intent:** `comparison`
- **Sub-agents:** `structured`
- **Latency:** 14.53 ms
- **Validation score:** 1.0
- **Sources:** brand, region, quarter

**Suggested follow-ups:**
- How does Corona distribution look in LATAM for Q3 2024?
- Show marketing ROI trend for Corona in LATAM.
- What KPIs and tables are available?

## Answer

Based on internal FMCG data and documents:


**Structured data result**

```sql
SELECT brand, region, quarter, spend_usd_m, impressions_m, roi_pct, channel FROM marketing_campaigns WHERE brand = 'Corona' AND region = 'LATAM' ORDER BY quarter
```

| brand | region | quarter | spend_usd_m | impressions_m | roi_pct | channel |
| --- | --- | --- | --- | --- | --- | --- |
| Corona | LATAM | Q1 2024 | 6.8 | 285 | 110 | TV |
| Corona | LATAM | Q1 2025 | 6.8 | 285 | 135 | TV |
| Corona | LATAM | Q2 2024 | 6.8 | 285 | 111 | TV |
| Corona | LATAM | Q3 2024 | 6.8 | 285 | 146 | TV |
| Corona | LATAM | Q4 2024 | 6.8 | 285 | 116 | TV |


**Synthesis**: Combined structured metrics and policy documents for the same brands, regions, and quarters.
