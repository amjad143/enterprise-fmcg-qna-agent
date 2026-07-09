# Question 12

**Question:** Show me metadata for available brands and regions

- **Intent:** `metadata`
- **Sub-agents:** `metadata`
- **Latency:** 3.55 ms
- **Validation score:** 1.0
- **Sources:** business_hierarchy.json, schema

**Suggested follow-ups:**
- What KPIs and tables are available?

## Answer

Based on internal FMCG data and documents:


**Available datasets (SQL tables)**
`distribution_metrics`, `marketing_campaigns`, `product_catalog`, `sales_performance`

**KPIs**
`revenue_usd_m`, `volume_hl`, `market_share_pct`, `spend_usd_m`, `roi_pct`, `distribution_pct`, `out_of_stock_pct`

**Dimensions**
brand, region, country, quarter, channel, category

**Brands**
Budweiser, Corona, Stella Artois, Michelob Ultra, Beck's

**Regions**
North America, EMEA, LATAM, APAC

**Policy / strategy documents**
budweiser_brand_strategy_2024, corona_marketing_playbook, emea_pricing_guidelines, supply_chain_policy


**Synthesis**: Combined structured metrics and policy documents for the same brands, regions, and quarters.
