# The April 2024 UAE flood: a reinsurance view

A short project on the UAE non-life insurance market and on how the April 2024 floods moved through a property catastrophe excess of loss (cat XL) programme. Built with public data only.

**Live dashboard:** https://uae-flood-reinsurance.streamlit.app

## Key findings

1. **Reinsurance absorbed most of the flood.** In 2024 the UAE fire line had a gross incurred loss ratio of 199%, against 79% net of reinsurance. For all property & liability lines the figures are 98% gross and 68% net (CBUAE 2024, tables 14A and 15A).
2. **The market is growing fast.** UAE gross written premium rose from USD 14.5bn in 2023 to USD 17.7bn in 2024 (+22%); fire premiums grew 38% and motor 37% (CBUAE 2024, table 2A).
3. **One event, mostly ceded.** For an illustrative insurer with 5% of the UAE property market and a three-layer cat XL programme (15 xs 15, 30 xs 30, 60 xs 60, USD m), the flood would cause a gross loss of USD 90-115m, of which the insurer keeps USD 15m and reinsurers pay 83-87%.

## What is data and what is an assumption

| Item | Type | Source |
| --- | --- | --- |
| UAE premiums and loss ratios by line | Data | Central Bank of the UAE, Annual Statistical Report for the Insurance Sector 2024 |
| Saudi premiums and motor claims ratio | Data | Saudi Insurance Authority, Saudi Insurance Market Report 2025 |
| UAE property insured loss, April 2024: USD 1.8-2.3bn | Public estimate | Gallagher Re, Arabian Gulf floods event response, June 2024 |
| GDP for insurance penetration | Data | World Bank, NY.GDP.MKTP.CD |
| Insurer's market share (5%) | **Assumption** | Illustrative, adjustable in the dashboard |
| Cat XL programme structure | **Assumption** | Illustrative, adjustable in the dashboard |

Currencies are converted at the fixed pegs of AED 3.6725 and SAR 3.75 per USD.

## Limits

- Loss ratios by line are available for 2024 only in the CBUAE 2024 report, so there is no year-on-year comparison by line.
- Net loss ratios are calculated on net premiums, so the gap between gross and net is not exactly the share of losses ceded.
- The scenario applies a single event. It ignores reinstatement premiums, other events in the year and per-risk covers, and it is **not a price**: pricing a layer needs the full loss distribution from a catastrophe model.

## Repository

```
app.py                     Streamlit dashboard
scenario.py                Cat XL scenario functions (tested)
data/processed/market.csv  Cleaned data, one row per figure, with source and page
requirements.txt           Python packages
```

Run locally:

```
pip install -r requirements.txt
streamlit run app.py
```

## Author

Marco Gjetja, MSc student in Actuarial Sciences, Risk and Data Analysis, Università Cattolica del Sacro Cuore, Milan. [LinkedIn](https://www.linkedin.com/in/marco-g-20060a268)

I used AI tools for coding support; every figure was checked against the source documents listed above.
