
import numpy as np
import pandas as pd


# Budget configuration
STANDARD_MONTHLY_BUDGET = 500.0

MIN_MONTHLY_BUDGET = 250.0
MAX_MONTHLY_BUDGET = 1000.0

MAX_BUDGET_INCREASE = 0.20
MAX_BUDGET_DECREASE = 0.20

RESTART_BUDGET_MULTIPLIER = 0.80


# Performance evaluation configuration
ROLLING_WINDOW_MONTHS = 3
MIN_HISTORY_MONTHS = 6

CONVERSION_GROWTH_THRESHOLD = 0.10
CONVERSION_DECLINE_THRESHOLD = -0.10

CPA_WORSENING_THRESHOLD = 0.10
CPA_STABILITY_TOLERANCE = 0.05


# Campaign pause and restart configuration
ZERO_CONVERSION_MONTHS_TO_PAUSE = 1
MIN_SPENDING_RATE_TO_EVALUATE = 0.80

PAUSED_MONTHS_TO_RESTART = 3


def evaluate_campaign_performance(
    campaign_history: pd.DataFrame,
) -> dict:
    """
    Compare the latest 3 active months against the previous 3 active months.

    Returns conversion and CPA trends using historical campaign performance.
    """

    required_columns = {
        "campaign_id",
        "year",
        "month",
        "conversions",
        "actual_cost",
    }

    missing_columns = required_columns - set(campaign_history.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    if campaign_history.empty:
        raise ValueError("Campaign history cannot be empty.")

    if campaign_history["campaign_id"].nunique() != 1:
        raise ValueError("History must contain exactly one campaign.")

    if campaign_history.duplicated(
        subset=["campaign_id", "year", "month"]
    ).any():
        raise ValueError("Duplicate campaign-month records found.")

    if (
        campaign_history[["conversions", "actual_cost"]]
        .isna()
        .any()
        .any()
    ):
        raise ValueError("Conversions and actual_cost cannot contain nulls.")

    if (
        (campaign_history["conversions"] < 0).any()
        or (campaign_history["actual_cost"] < 0).any()
    ):
        raise ValueError("Conversions and actual_cost cannot be negative.")

    history = campaign_history.sort_values(
        ["year", "month"]
    ).reset_index(drop=True)

    history = history.tail(MIN_HISTORY_MONTHS)

    if len(history) < MIN_HISTORY_MONTHS:
        return {
            "campaign_id": history["campaign_id"].iloc[0],
            "history_available": False,
            "conversion_growth": np.nan,
            "cpa_growth": np.nan,
            "previous_conversions": np.nan,
            "recent_conversions": np.nan,
            "previous_cpa": np.nan,
            "recent_cpa": np.nan,
        }

    previous = history.iloc[:ROLLING_WINDOW_MONTHS]
    recent = history.iloc[ROLLING_WINDOW_MONTHS:]

    previous_conversions = previous["conversions"].sum()
    recent_conversions = recent["conversions"].sum()

    previous_cost = previous["actual_cost"].sum()
    recent_cost = recent["actual_cost"].sum()

    previous_cpa = (
        previous_cost / previous_conversions
        if previous_conversions > 0
        else np.nan
    )

    recent_cpa = (
        recent_cost / recent_conversions
        if recent_conversions > 0
        else np.nan
    )

    conversion_growth = (
        (recent_conversions - previous_conversions)
        / previous_conversions
        if previous_conversions > 0
        else np.nan
    )

    cpa_growth = (
        (recent_cpa - previous_cpa) / previous_cpa
        if pd.notna(previous_cpa)
        and pd.notna(recent_cpa)
        and previous_cpa > 0
        else np.nan
    )

    return {
        "campaign_id": history["campaign_id"].iloc[0],
        "history_available": True,
        "previous_conversions": int(previous_conversions),
        "recent_conversions": int(recent_conversions),
        "previous_cpa": float(previous_cpa),
        "recent_cpa": float(recent_cpa),
        "conversion_growth": float(conversion_growth),
        "cpa_growth": float(cpa_growth),
    }


def decide_budget_adjustment(
    evaluation: dict,
    current_budget: float,
) -> dict:
    """
    Decide whether to increase, decrease, or maintain a campaign budget
    based on historical conversion and CPA trends.
    """

    if not np.isfinite(current_budget) or current_budget <= 0:
        raise ValueError("Current budget must be a positive finite number.")

    if not evaluation.get("history_available", False):
        return {
            "decision": "maintain",
            "current_budget": float(current_budget),
            "new_budget": float(current_budget),
            "adjustment_rate": 0.0,
            "reason": "Insufficient performance history.",
        }

    conversion_growth = evaluation["conversion_growth"]
    cpa_growth = evaluation["cpa_growth"]

    # Missing trend values mean we cannot confidently adjust the budget.
    if not np.isfinite(conversion_growth) or not np.isfinite(cpa_growth):
        return {
            "decision": "maintain",
            "current_budget": float(current_budget),
            "new_budget": float(current_budget),
            "adjustment_rate": 0.0,
            "reason": "Insufficient data for reliable trend comparison.",
        }

    decision = "maintain"
    adjustment_rate = 0.0
    reason = "Performance does not meet adjustment criteria."

    # Increase budget when conversions grow and CPA is stable or improving.
    if (
        conversion_growth >= CONVERSION_GROWTH_THRESHOLD
        and cpa_growth <= CPA_STABILITY_TOLERANCE
    ):
        decision = "increase"
        adjustment_rate = MAX_BUDGET_INCREASE
        reason = "Conversions increased and CPA remained stable or improved."

    # Decrease budget when conversions decline and CPA worsens.
    elif (
        conversion_growth <= CONVERSION_DECLINE_THRESHOLD
        and cpa_growth >= CPA_WORSENING_THRESHOLD
    ):
        decision = "decrease"
        adjustment_rate = -MAX_BUDGET_DECREASE
        reason = "Conversions declined and CPA worsened."

    if decision == "increase":
        new_budget = min(
            current_budget * (1 + adjustment_rate),
            MAX_MONTHLY_BUDGET,
        )

    elif decision == "decrease":
        new_budget = max(
            current_budget * (1 + adjustment_rate),
            MIN_MONTHLY_BUDGET,
        )

    else:
        new_budget = current_budget

    new_budget = round(float(new_budget), 2)

    return {
        "decision": decision,
        "current_budget": float(current_budget),
        "new_budget": new_budget,
        "adjustment_rate": round(
            (new_budget - current_budget) / current_budget,
            4,
        ),
        "reason": reason,
    }


def evaluate_pause_decision(
    monthly_performance: dict,
) -> dict:
    """
    Decide whether a campaign should be paused based on one month's
    conversion and spending performance.

    A campaign is paused when it generates zero conversions
    and spends at least 80% of its allocated budget.
    """

    required_fields = {
        "campaign_id",
        "conversions",
        "allocated_budget",
        "actual_cost",
    }

    missing_fields = required_fields - set(monthly_performance)

    if missing_fields:
        raise ValueError(
            f"Missing required fields: {sorted(missing_fields)}"
        )

    conversions = monthly_performance["conversions"]
    allocated_budget = monthly_performance["allocated_budget"]
    actual_cost = monthly_performance["actual_cost"]

    values = [conversions, allocated_budget, actual_cost]

    if not all(np.isfinite(value) for value in values):
        raise ValueError("Performance values must be finite.")

    if conversions < 0 or actual_cost < 0:
        raise ValueError("Conversions and actual cost cannot be negative.")

    if allocated_budget <= 0:
        raise ValueError("Allocated budget must be positive.")

    spending_rate = actual_cost / allocated_budget

    should_pause = (
        conversions == 0
        and spending_rate >= MIN_SPENDING_RATE_TO_EVALUATE
    )

    if should_pause:
        reason = (
            "Zero conversions despite spending at least "
            "80% of the allocated budget."
        )
    elif conversions == 0:
        reason = (
            "Zero conversions, but spending was below the "
            "80% evaluation threshold."
        )
    else:
        reason = "Campaign generated conversions; continue monitoring."

    return {
        "campaign_id": monthly_performance["campaign_id"],
        "should_pause": should_pause,
        "conversions": int(conversions),
        "spending_rate": round(float(spending_rate), 4),
        "reason": reason,
    }


def update_campaign_state(
    state: dict,
    monthly_performance: dict | None = None,
    budget_decision: dict | None = None,
) -> dict:
    """
    Update a campaign's state after one calendar month.

    Active campaign:
        - Evaluate pause condition.
        - If not paused, apply the budget decision.

    Paused campaign:
        - Increment consecutive paused months.
        - Restart after 3 consecutive paused months.
        - Restart at 80% of the previous budget.
    """

    required_fields = {
        "campaign_id",
        "status",
        "current_budget",
        "previous_budget",
        "consecutive_paused_months",
        "restart_count",
    }

    missing_fields = required_fields - set(state)

    if missing_fields:
        raise ValueError(
            f"Missing state fields: {sorted(missing_fields)}"
        )

    if state["status"] not in {"active", "paused"}:
        raise ValueError("Status must be 'active' or 'paused'.")

    new_state = state.copy()

    current_budget = float(state["current_budget"])
    previous_budget = float(state["previous_budget"])
    paused_months = state["consecutive_paused_months"]
    restart_count = state["restart_count"]

    if not np.isfinite(current_budget) or current_budget <= 0:
        raise ValueError("Current budget must be positive and finite.")

    if not np.isfinite(previous_budget) or previous_budget <= 0:
        raise ValueError("Previous budget must be positive and finite.")

    if (
        not isinstance(paused_months, (int, np.integer))
        or paused_months < 0
    ):
        raise ValueError("Paused months must be a non-negative integer.")

    if not isinstance(restart_count, (int, np.integer)) or restart_count < 0:
        raise ValueError("Restart count must be a non-negative integer.")

    event = "no_change"
    reset_performance_history = False

    # --------------------------------------------------
    # CASE 1: Campaign is currently paused
    # --------------------------------------------------
    if state["status"] == "paused":

        if monthly_performance is not None or budget_decision is not None:
            raise ValueError(
                "Paused campaigns cannot receive monthly performance "
                "or budget decisions."
            )

        new_state["consecutive_paused_months"] += 1

        if (
            new_state["consecutive_paused_months"]
            >= PAUSED_MONTHS_TO_RESTART
        ):
            restart_budget = (
                previous_budget * RESTART_BUDGET_MULTIPLIER
            )

            restart_budget = min(
                max(restart_budget, MIN_MONTHLY_BUDGET),
                MAX_MONTHLY_BUDGET,
            )

            new_state["status"] = "active"
            new_state["current_budget"] = round(restart_budget, 2)
            new_state["previous_budget"] = round(restart_budget, 2)
            new_state["consecutive_paused_months"] = 0
            new_state["restart_count"] += 1

            event = "restarted"
            reset_performance_history = True

        else:
            event = "remaining_paused"

    # --------------------------------------------------
    # CASE 2: Campaign is currently active
    # --------------------------------------------------
    else:

        if monthly_performance is None:
            raise ValueError(
                "Active campaigns require monthly performance data."
            )

        if monthly_performance["campaign_id"] != state["campaign_id"]:
            raise ValueError("Campaign IDs do not match.")

        pause_result = evaluate_pause_decision(monthly_performance)

        if pause_result["should_pause"]:

            new_state["status"] = "paused"
            new_state["previous_budget"] = current_budget
            new_state["consecutive_paused_months"] = 0

            event = "paused"

        elif budget_decision is not None:

            new_budget = float(budget_decision["new_budget"])

            if not np.isfinite(new_budget):
                raise ValueError("New budget must be finite.")

            if not (
                MIN_MONTHLY_BUDGET
                <= new_budget
                <= MAX_MONTHLY_BUDGET
            ):
                raise ValueError("New budget is outside allowed limits.")

            new_state["current_budget"] = round(new_budget, 2)
            new_state["previous_budget"] = round(new_budget, 2)

            event = budget_decision["decision"]

        # A running campaign has no consecutive paused months.
        new_state["consecutive_paused_months"] = 0

    return {
        "state": new_state,
        "event": event,
        "reset_performance_history": reset_performance_history,
    }
