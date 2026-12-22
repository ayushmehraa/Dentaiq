
from pathlib import Path
import calendar

import pandas as pd


REPORT_COLUMNS = [
    "Platform",
    "Full Office Name",
    "Campaign Name",
    "Clicks / Reach",
    "Impressions",
    "Conversion / Results",
    "Cost",
    "CPC",
    "CPA",
]


def build_campaign_report(
    performance: pd.DataFrame,
    campaign_definitions: pd.DataFrame,
    offices: pd.DataFrame,
) -> dict:
    """
    Build the final Campaign Report, organized by year and month.

    Returns:
        {
            2024: {
                1: January DataFrame,
                ...
                12: December DataFrame
            },
            ...
        }

    Only active campaigns are included because the performance
    dataset contains active campaign-month records only.
    """

    # Required input columns
    performance_required = {
        "campaign_id",
        "office_id",
        "platform",
        "year",
        "month",
        "actual_cost",
        "impressions",
        "clicks",
        "reach",
        "conversions",
        "cpc",
        "cpa",
    }

    campaign_required = {
        "campaign_id",
        "office_id",
        "platform",
        "campaign_name",
        "year",
    }

    office_required = {
        "office_id",
        "office_name",
    }

    # Validate input schemas
    if not performance_required.issubset(performance.columns):
        missing = performance_required - set(performance.columns)
        raise ValueError(
            f"Missing performance columns: {sorted(missing)}"
        )

    if not campaign_required.issubset(campaign_definitions.columns):
        missing = campaign_required - set(campaign_definitions.columns)
        raise ValueError(
            f"Missing campaign columns: {sorted(missing)}"
        )

    if not office_required.issubset(offices.columns):
        missing = office_required - set(offices.columns)
        raise ValueError(
            f"Missing office columns: {sorted(missing)}"
        )

    # Validate lookup uniqueness
    if campaign_definitions["campaign_id"].duplicated().any():
        raise ValueError("Duplicate campaign_id in campaign definitions.")

    if offices["office_id"].duplicated().any():
        raise ValueError("Duplicate office_id in offices.")

    if performance.duplicated(subset=["campaign_id", "year", "month"]).any():
        raise ValueError("Duplicate campaign-month records in performance.")

    # Validate months
    if not performance["month"].between(1, 12).all():
        raise ValueError("Month values must be between 1 and 12.")

    # Prepare campaign lookup
    campaign_lookup = campaign_definitions[
        [
            "campaign_id",
            "office_id",
            "platform",
            "campaign_name",
            "year",
        ]
    ]

    # Attach campaign names and verify campaign relationships
    report = performance.merge(
        campaign_lookup,
        on="campaign_id",
        how="left",
        suffixes=("_performance", "_campaign"),
        validate="many_to_one",
        indicator=True,
    )

    if (report["_merge"] != "both").any():
        raise ValueError(
            "Some performance records have no matching campaign definition."
        )

    report = report.drop(columns="_merge")

    # Verify office, platform, and year consistency
    for field in ["office_id", "platform", "year"]:
        performance_field = f"{field}_performance"
        campaign_field = f"{field}_campaign"

        if not (
            report[performance_field] == report[campaign_field]
        ).all():
            raise ValueError(
                f"{field} mismatch between performance and campaign definitions."
            )

    # report = report.drop(
    #     columns=[
    #         "office_id_performance",
    #         "platform_performance",
    #         "year_performance",
    #         "office_id_campaign",
    #         "platform_campaign",
    #         "year_campaign",
    #     ]
    # )
    
    
    # Keep the performance values as the canonical values
    report = report.rename(
        columns={
            "office_id_performance": "office_id",
            "platform_performance": "platform",
            "year_performance": "year",
        }
    )

    # Remove the duplicate campaign-definition columns
    report = report.drop(
        columns=[
            "office_id_campaign",
            "platform_campaign",
            "year_campaign",
        ]
    )

    
    

    # Attach full office names
    report = report.merge(
        offices[["office_id", "office_name"]],
        on="office_id",
        how="left",
        validate="many_to_one",
        indicator=True,
    )

    if (report["_merge"] != "both").any():
        raise ValueError(
            "Some campaign records have no matching office."
        )

    report = report.drop(columns="_merge")

    # Build the platform-specific Clicks / Reach column
    report["Clicks / Reach"] = pd.Series(
        pd.NA,
        index=report.index,
        dtype="Int64",
    )

    google_mask = report["platform"] == "Google Ads"
    meta_mask = report["platform"] == "Meta Ads"

    if not (google_mask | meta_mask).all():
        raise ValueError("Unexpected advertising platform found.")

    if report.loc[google_mask, "clicks"].isna().any():
        raise ValueError("Google Ads records contain missing clicks.")

    if report.loc[meta_mask, "reach"].isna().any():
        raise ValueError("Meta Ads records contain missing reach.")

    report.loc[google_mask, "Clicks / Reach"] = (
        report.loc[google_mask, "clicks"].astype("Int64")
    )

    report.loc[meta_mask, "Clicks / Reach"] = (
        report.loc[meta_mask, "reach"].astype("Int64")
    )


    # Map internal fields to the actual source-report columns
    report["Platform"] = report["platform"]
    report["Full Office Name"] = report["office_name"]
    report["Campaign Name"] = report["campaign_name"]
    report["Clicks / Reach"] = report["Clicks / Reach"]
    report["Impressions"] = report["impressions"]
    report["Conversion / Results"] = report["conversions"]
    report["Cost"] = report["actual_cost"]
    report["CPC"] = report["cpc"]
    report["CPA"] = report["cpa"]


    # Keep exactly the nine confirmed report columns
    report = report[REPORT_COLUMNS + ["year", "month"]]

    # Organize the report by year and month
    campaign_reports = {}

    years = sorted(report["year"].unique())

    for year in years:
        campaign_reports[int(year)] = {}

        for month in range(1, 13):
            monthly_report = report.loc[
                (report["year"] == year)
                & (report["month"] == month),
                REPORT_COLUMNS,
            ].copy()

            monthly_report = monthly_report.sort_values(
                ["Full Office Name", "Campaign Name"]
            ).reset_index(drop=True)

            campaign_reports[int(year)][month] = monthly_report

    return campaign_reports


def export_campaign_reports(
    campaign_reports: dict,
    output_dir: str | Path,
) -> list[Path]:
    """
    Export one Excel workbook per year, with 12 monthly worksheets.
    """

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    output_files = []

    for year, monthly_reports in sorted(campaign_reports.items()):
        file_path = output_dir / f"Campaign_Report_{year}.xlsx"

        with pd.ExcelWriter(file_path, engine="openpyxl") as writer:

            for month in range(1, 13):
                monthly_report = monthly_reports[month]

                sheet_name = calendar.month_name[month]

                monthly_report.to_excel(
                    writer,
                    sheet_name=sheet_name,
                    index=False,
                )

        output_files.append(file_path)

    return output_files