# Question 11

**Question:** What is Budweiser distribution in Germany for Q3 2024?

- **Intent:** `temporal`
- **Sub-agents:** `structured`
- **Latency:** 9.59 ms
- **Validation score:** 1.0
- **Sources:** brand, region, country

**Suggested follow-ups:**
- How does Budweiser distribution look in North America for Q3 2024?
- Show marketing ROI trend for Budweiser in North America.
- What KPIs and tables are available?

## Answer

Based on internal FMCG data and documents:


**Structured data result**

```sql
SELECT brand, region, country, quarter, distribution_pct, out_of_stock_pct FROM distribution_metrics WHERE brand = 'Budweiser' AND country = 'Germany' AND quarter = 'Q3 2024' ORDER BY quarter LIMIT 20
```

| brand | region | country | quarter | distribution_pct | out_of_stock_pct |
| --- | --- | --- | --- | --- | --- |
| Budweiser | EMEA | Germany | Q3 2024 | 84 | 3.4 |


**Synthesis**: Combined structured metrics and policy documents for the same brands, regions, and quarters.
