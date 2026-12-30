# Power BI Service deployment checklist

1. Open and refresh `powerbi/IFMG_Analytics.pbip` in Power BI Desktop on Windows. Compare the cards to `docs/validation.json`; confirm all three pages and report cross-filtering.
2. Check Azure Maps permissions and connectivity. Geography labels are generalised and no personal location data is present.
3. Export to PBIX if desired; sign in with an appropriate separate organisational or educational account with workspace permission. Do not use a production workspace.
4. Publish to a sandbox workspace only if authorised. Check dataset refresh, viewer access, report interactions, mobile layout and dashboard tiles if you create them in the Service.
5. Review sharing permissions before granting access. Public GitHub distribution contains aggregates and a protected certificate only; Power BI Service publication is optional, separate and not performed here.

No Microsoft account, Power BI Service licence, tenant availability or refresh is assumed. For Microsoft certification, refer to the current official [Power BI Data Analyst Associate credential](https://learn.microsoft.com/en-us/credentials/certifications/data-analyst-associate/).
