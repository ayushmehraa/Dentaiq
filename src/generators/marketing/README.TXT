DENTAL OPERATIONS ANALYTICS — MARKETING GENERATORS
==================================================

Purpose
-------
This package simulates marketing strategy assignment and monthly paid
campaign activity for the synthetic dental offices.

The current simulation covers 15 offices and the years 2024, 2025, and 2026.
The final synthetic Campaign Report is intended to mirror the confirmed
source-report structure. Internal simulation tables can contain additional
fields that do not appear in that final report.

IMPLEMENTED MODULES
-------------------

1. strategy.py
   Main function: assign_marketing_strategies(offices, seed=RANDOM_SEED)

   Assigns one marketing strategy to each office:
   - continuous
   - periodic
   - organic_referral

   The current allocation is exactly:
   - 4 continuous offices
   - 6 periodic offices
   - 5 organic_referral offices

   Assignment is reproducible using the supplied seed and is validated
   against the office input, including required columns, duplicate office
   identifiers, and the expected office count.

2. campaigns.py
   Main function: generate_campaign_definitions(marketing_strategy, years,
   seed=RANDOM_SEED)

   Creates annual campaign definitions for each office and platform.
   The current design creates one Google Ads campaign and one Meta Ads
   campaign per office per year.

   For 15 offices, two platforms, and three years, this produces 90 campaign
   definitions. Campaign identifiers follow a stable pattern such as:
   OFF01_GGL_2024_01
   OFF01_META_2024_01

   Each definition includes internal fields such as campaign_id, office_id,
   platform, campaign_name, year, initial_monthly_budget, and
   marketing_strategy.

   Initial monthly budgets are generated once per campaign from a normal
   distribution centred on $500 with a standard deviation of $75 and a
   minimum of $250. These are configurable synthetic assumptions, not
   observed industry benchmarks. Budget changes in future months are intended
   to be handled separately by a budget-optimization module.

3. schedule.py
   Main function: generate_campaign_schedule(campaign_definitions,
   seed=RANDOM_SEED)

   Creates a 12-month activity schedule for every annual campaign. Each
   campaign receives one row for each month, with is_active indicating
   whether it runs in that month.

   The schedule has 1,080 rows for 90 campaigns across 12 months. Active
   month counts are constrained by strategy and platform:
   - continuous: Google Ads 9–12 months; Meta Ads 6–12 months
   - periodic: Google Ads 3–7 months; Meta Ads 2–6 months
   - organic_referral: Google Ads 0–3 months; Meta Ads 0–2 months

   Month selection uses configured seasonality weights and a seeded random
   generator. Inactive campaigns remain in this internal schedule, even
   though they are omitted from the corresponding monthly source-report
   worksheet.

4. performance.py
   Main function: generate_monthly_performance(campaign_definitions,
   campaign_schedule, seed=RANDOM_SEED)

   Generates monthly performance records for active campaigns only. The
   current output was validated at 458 rows and 19 columns for the current
   generated schedule.

   The internal performance dataset includes:
   - campaign_id, office_id, platform, year, month
   - allocated_budget, spending_category, spending_rate, actual_cost
   - cpm, impressions
   - clicks (Google Ads) or reach (Meta Ads)
   - ctr (Google Ads) or frequency (Meta Ads)
   - conversions, conversion_rate, cpc, cpa

   Platform-specific simulation logic:
   - Google Ads: impressions lead to clicks using a simulated CTR; conversions
     are generated from clicks.
   - Meta Ads: impressions and simulated frequency determine reach;
     conversions are generated from reach.
   - Google CPC follows cost divided by clicks.
   - Meta CPC follows the source-report convention of cost divided by reach.
   - CPA follows cost divided by conversions.
   - A zero denominator produces 0 for CPC or CPA, matching the agreed
     report convention.

   Spending is generated relative to allocated budget using configured
   spending categories. The current categories model near-full spending,
   moderate underspending, significant underspending, and slight overspending.
   Actual cost is kept separate from allocated budget.

   The generated conversions are platform-reported conversion/results
   counts. They must not be interpreted automatically as individual leads,
   appointments booked, or newly acquired patients.

   The module has been validated for active-row counts, campaign-month
   uniqueness, platform-specific nullability, spending and cost calculations,
   impressions, CPM, clicks/reach, conversion ranges, CPC, CPA, and
   reproducibility.

PLANNED / NOT YET IMPLEMENTED
-----------------------------
budget_optimizer.py
   This module is planned but is not confirmed as implemented. Its intended
   responsibility is to evaluate recent campaign performance and adjust
   future allocated budgets. It should use only information available up to
   the decision month, avoiding future-data leakage.

FINAL CAMPAIGN REPORT MAPPING
-----------------------------
The confirmed external Campaign Report has nine columns:
1. Platform
2. Full Office Name
3. Campaign Name
4. Clicks / Reach
5. Impressions
6. Conversion / Results
7. Cost
8. CPC
9. CPA

The internal performance table is deliberately richer than the external
report. The report-generation step should map:
- Google Ads Clicks / Reach <- clicks
- Meta Ads Clicks / Reach <- reach
- Conversion / Results <- conversions
- Cost <- actual_cost
- CPC <- cpc
- CPA <- cpa

The final report also needs the office's full name and campaign name. It is
structured as an annual workbook with monthly worksheets. Only active
campaigns appear in each month's worksheet. The final report-generation
module/workflow is a separate next step; do not assume it is already
implemented.

CONFIGURATION AND INTERPRETATION
--------------------------------
CPM, CTR, frequency, conversion-rate, spending-category, budget, and
seasonality ranges are synthetic simulation assumptions. They are
configurable inputs for generating plausible test data, not claims about
actual Google Ads or Meta Ads benchmarks.