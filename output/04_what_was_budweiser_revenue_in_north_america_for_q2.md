# Question 4

**Question:** What was Budweiser revenue in North America for Q2 2024?

- **Intent:** `temporal`
- **Sub-agents:** `structured`
- **Latency:** 19.76 ms
- **Validation score:** 1.0
- **Sources:** brand, region, quarter

**Suggested follow-ups:**
- How does Budweiser distribution look in North America for Q3 2024?
- Show marketing ROI trend for Budweiser in North America.
- What KPIs and tables are available?

## Answer

Based on internal FMCG data and documents:


**Structured data result**

```sql
SELECT brand, region, quarter, revenue_usd_m, volume_hl, market_share_pct FROM sales_performance WHERE brand = 'Budweiser' AND region = 'North America' AND quarter = 'Q2 2024' ORDER BY quarter
```

| brand | region | quarter | revenue_usd_m | volume_hl | market_share_pct |
| --- | --- | --- | --- | --- | --- |
| Budweiser | North America | Q2 2024 | 1501.44 | 42540 | 9.2 |


**Synthesis**: Combined structured metrics and policy documents for the same brands, regions, and quarters.
