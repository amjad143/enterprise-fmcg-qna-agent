# Question 8

**Question:** What are latest industry trends for premium beer? (web)

- **Intent:** `temporal`
- **Sub-agents:** `structured, web_search`
- **Latency:** 13.95 ms
- **Validation score:** 1.0
- **Sources:** brand, region, quarter, https://example.com/beer-market-2024, https://example.com/latam-beverage

**Suggested follow-ups:**
- How does Budweiser distribution look in North America for Q3 2024?
- Show marketing ROI trend for Budweiser in North America.
- What KPIs and tables are available?

## Answer

Based on internal FMCG data and documents:


**Structured data result**

```sql
SELECT brand, region, quarter, revenue_usd_m, volume_hl FROM sales_performance ORDER BY revenue_usd_m DESC LIMIT 10
```

| brand | region | quarter | revenue_usd_m | volume_hl |
| --- | --- | --- | --- | --- |
| Stella Artois | LATAM | Q4 2024 | 1558.8 | 44166 |
| Budweiser | LATAM | Q2 2024 | 1557.72 | 44135 |
| Corona | LATAM | Q1 2025 | 1556.04 | 44087 |
| Beck's | LATAM | Q2 2024 | 1553.16 | 44006 |
| Beck's | EMEA | Q1 2025 | 1545.24 | 43781 |
| Stella Artois | North America | Q1 2025 | 1543.32 | 43727 |
| Michelob Ultra | APAC | Q1 2025 | 1543.08 | 43720 |
| Corona | LATAM | Q4 2024 | 1540.32 | 43642 |
| Corona | EMEA | Q3 2024 | 1538.4 | 43588 |
| Beck's | EMEA | Q4 2024 | 1529.52 | 43336 |

**External context (demo curated search)**

**Global beer market outlook 2024**
Premium and light beer segments continue to outpace standard lager in North America. Digital marketing ROI remains a focus for major brewers.
_https://example.com/beer-market-2024_

**LATAM beverage trends**
Corona and local premium brands see summer volume peaks in Mexico and Brazil.
_https://example.com/latam-beverage_

_Note: Production deployment would use a live search API with caching and source verification._


**Synthesis**: Combined structured metrics and policy documents for the same brands, regions, and quarters.
