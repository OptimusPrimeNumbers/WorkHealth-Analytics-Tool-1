from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple, Union

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


# ============================================================
# SOTA VISUAL UTILITIES (pandas + Plotly)
# - Correctness & robustness (empty data, missing cols, NaNs)
# - Performance (vectorized mapping, avoid row-wise apply where possible)
# - Visual consistency (layout, borders, tick formats)
# - Maintainability (type hints, docstrings, centralized style)
# - Reproducibility (optional sampling with seed; optional save helper)
#
# Based on your original file. :contentReference[oaicite:0]{index=0}
# ============================================================

# ---------- PALETTES ----------

SCHEME_CATEGORY10 = px.colors.qualitative.D3
SCHEMEBLUES_5 = px.colors.sequential.Blues[1:6]
SEQUENTIAL_REDS = px.colors.sequential.Reds
SEQUENTIAL_GREYS = px.colors.sequential.Greys

# Resource Flow (parallel categories) colorscale
FLOW_COLOR_YES = "rgba(31, 119, 180, 1)"
FLOW_COLOR_NO = "rgba(255, 127, 14, 1)"
FLOW_COLOR_DONTKNOW = "rgba(1, 1, 1, 1)"

FLOW_COLORSCALE = [
    [0.0, FLOW_COLOR_YES],
    [0.5, FLOW_COLOR_NO],
    [1.0, FLOW_COLOR_DONTKNOW],
]
FLOW_COLORSCALE_GRAY = [
    [0.0, "#111111"],
    [0.5, "#777777"],
    [1.0, "#DDDDDD"],
]


# ---------- GLOBAL STYLE ----------

BAR_BORDER = dict(color="black", width=0.8)
DEFAULT_MARGIN = dict(l=10, r=10, t=55, b=10)
DEFAULT_TRANSITION = {"duration": 500, "easing": "cubic-in-out"}
DEFAULT_LEGEND = dict(orientation="h", x=0.5, xanchor="center", y=-0.15, yanchor="top")


def _is_grayscale_theme(palette: Optional[Sequence[str]]) -> bool:
    return bool(palette) and palette[0] == "#111111"


def apply_layout(
    fig: go.Figure,
    title: str,
    *,
    showlegend: bool = True,
    margin: Optional[dict] = None,
    transition: Optional[dict] = None,
) -> go.Figure:
    """Apply consistent dashboard layout across figures."""
    fig.update_layout(
        title=title,
        title_x=0.5,
        margin=margin or DEFAULT_MARGIN,
        transition=transition or DEFAULT_TRANSITION,
        showlegend=showlegend,
    )
    if showlegend:
        fig.update_layout(legend=DEFAULT_LEGEND)
    return fig


def no_data_figure(title: str, message: str) -> go.Figure:
    """Return a Plotly figure with a centered 'no data' annotation."""
    fig = go.Figure()
    fig.update_layout(
        title=title,
        title_x=0.5,
        xaxis={"visible": False},
        yaxis={"visible": False},
        margin=DEFAULT_MARGIN,
    )
    fig.add_annotation(
        text=message,
        x=0.5,
        y=0.5,
        xref="paper",
        yref="paper",
        showarrow=False,
        font=dict(size=14),
    )
    return fig


def save_figure(fig: go.Figure, path: str, **kwargs: Any) -> None:
    """
    Optional helper to save figures reproducibly.
    Requires kaleido for image export: pip install -U kaleido
    """
    # Examples:
    # fig.write_image("out.png", scale=2)
    # fig.write_html("out.html", include_plotlyjs="cdn")
    if path.lower().endswith((".html",)):
        fig.write_html(path, **kwargs)
    else:
        fig.write_image(path, **kwargs)


# ---------- COLOR HELPERS ----------

def _apply_category10_blue_orange(palette: Optional[Sequence[str]]) -> List[str]:
    """
    Replace only Blue/Orange with schemeCategory10 (D3) unless grayscale theme.
    Keeps the rest (incl. black) as-is.
    """
    if _is_grayscale_theme(palette):
        return list(palette)  # type: ignore[arg-type]
    p = list(palette) if palette else []
    if len(p) >= 1:
        p[0] = SCHEME_CATEGORY10[0]
    if len(p) >= 2:
        p[1] = SCHEME_CATEGORY10[1]
    return p


def color_map(categories: Sequence[Any], palette: Sequence[str]) -> Dict[Any, str]:
    """Map categories to colors cycling through palette."""
    if not palette:
        palette = [SCHEME_CATEGORY10[0]]
    return {cat: palette[i % len(palette)] for i, cat in enumerate(categories)}


def get_specific_map(palette: Sequence[str]) -> Dict[str, str]:
    """Semantic mapping for common response values (keeps your original semantics)."""
    palette = _apply_category10_blue_orange(palette)

    def _p(i: int, fallback: str = "#000000") -> str:
        return palette[i] if len(palette) > i else fallback

    return {
        "Yes": _p(0, "#1f77b4"),
        "No": _p(1, "#ff7f0e"),
        "Don't know": _p(2, "#000000"),
        "Not sure": _p(2, "#000000"),
        "Maybe": _p(2, "#000000"),
        "Some of them": _p(2, "#000000"),
        "Uncertain": _p(2, "#000000"),
        "Often": _p(3, _p(0)),
        "Sometimes": _p(1, _p(0)),
        "Rarely": _p(0, "#1f77b4"),
        "Never": _p(4, _p(0)),
    }


# ---------- CORE METRICS ----------

def _counts(
    df_in: pd.DataFrame,
    col: str,
    *,
    order: Optional[Sequence[Any]] = None,
    sort_index: bool = False,
    add_pct: bool = False,
) -> pd.DataFrame:
    """
    Value counts for a column with optional categorical ordering and pct.
    Preserves your original semantics: no forced reindex to 0-count categories.
    """
    if col not in df_in.columns:
        raise ValueError(f"Column '{col}' not found in DataFrame.")

    c = df_in[col].value_counts(dropna=False)
    if sort_index:
        c = c.sort_index()

    out = c.reset_index()
    out.columns = [col, "count"]

    if order is not None:
        out[col] = pd.Categorical(out[col], categories=list(order), ordered=True)
        out = out.sort_values(col)

    if add_pct:
        total = int(out["count"].sum())
        if total > 0:
            out["pct"] = out["count"] / total
        else:
            out["pct"] = 0.0  # scalar; safe fallback for empty
    return out


def _resolve_bar_colors(
    categories: Sequence[Any],
    palette: Sequence[str],
    *,
    custom_colors: Optional[Mapping[Any, str]] = None,
) -> List[str]:
    specific_map = get_specific_map(palette)
    fallback = palette[0] if palette else SCHEME_CATEGORY10[0]
    colors: List[str] = []
    for x in categories:
        if custom_colors and x in custom_colors:
            colors.append(custom_colors[x])
        elif isinstance(x, str) and x in specific_map:
            colors.append(specific_map[x])
        else:
            colors.append(fallback)
    return colors


# ---------- OVERLAY BAR (MAIN WORKHORSE) ----------

def _create_overlay_bar(
    dff: pd.DataFrame,
    df_full: pd.DataFrame,
    col: str,
    title: str,
    legend_title: str,
    palette: Sequence[str],
    *,
    custom_order: Optional[Sequence[Any]] = None,
    orientation: str = "h",  # "h" or "v"
    custom_colors: Optional[Mapping[Any, str]] = None,
) -> go.Figure:
    """
    Overlay bar chart:

    - If NO filter: show a single colored series for Full Dataset.
    - If filter is active: show grey Full Dataset background + colored Filtered overlay.

    Metrics (counts and pct shares) are unchanged vs your intent: pct is within the shown dataset.
    """
    if orientation not in ("h", "v"):
        raise ValueError("orientation must be 'h' or 'v'.")

    palette = _apply_category10_blue_orange(palette)

    # Filter detection: subset smaller than full
    has_filter = len(dff) < len(df_full)
    df_primary = dff if has_filter else df_full

    # Robust empty-data handling
    if col not in df_primary.columns or col not in df_full.columns:
        raise ValueError(f"Column '{col}' must exist in both dff and df_full.")

    # If everything is NaN or no rows: show "no data"
    if df_primary.empty or df_primary[col].dropna().empty:
        return no_data_figure(title, f"No data for {legend_title}")

    # Primary counts/pct
    c_primary = _counts(df_primary, col, order=custom_order, add_pct=True)

    # Sorting when no explicit order (stable-ish)
    if custom_order is None:
        if orientation == "h":
            c_primary = c_primary.sort_values(["count", col], ascending=[True, True])
        else:
            c_primary = c_primary.sort_values(["count", col], ascending=[False, True])

    # Full background counts aligned to primary order
    c_full = None
    if has_filter:
        c_full = _counts(df_full, col, order=custom_order, add_pct=True)
        c_full = (
            c_full.set_index(col)
            .reindex(c_primary[col])
            .reset_index()
        )
        # Missing categories in full for the chosen primary set -> treat as 0
        c_full["count"] = c_full["count"].fillna(0).astype(int)
        c_full["pct"] = c_full["pct"].fillna(0.0).astype(float)

    # Colors for primary
    bar_colors = _resolve_bar_colors(list(c_primary[col]), palette, custom_colors=custom_colors)

    fig = go.Figure()
    tick_format = ".0%"

    if orientation == "h":
        x_primary, y_primary = c_primary["pct"], c_primary[col]
        if has_filter and c_full is not None:
            x_full, y_full = c_full["pct"], c_full[col]
            hover_full = (
                f"{legend_title}=%{{y}}<br>"
                f"Full Share=%{{x:.1%}}<br>"
                f"Count=%{{customdata}}<extra></extra>"
            )
            combined_data = list(zip(c_primary["count"], c_full["pct"]))
            hover_primary = (
                f"{legend_title}=%{{y}}<br>"
                f"Subset Share=%{{x:.1%}}<br>"
                f"Full Share=%{{customdata[1]:.1%}}<br>"
                f"Count=%{{customdata[0]}}<extra></extra>"
            )
            customdata_primary: Union[pd.Series, List[Tuple[int, float]]] = combined_data
        else:
            hover_primary = (
                f"{legend_title}=%{{y}}<br>"
                f"Share=%{{x:.1%}}<br>"
                f"Count=%{{customdata}}<extra></extra>"
            )
            customdata_primary = c_primary["count"]

    else:
        x_primary, y_primary = c_primary[col], c_primary["pct"]
        if has_filter and c_full is not None:
            x_full, y_full = c_full[col], c_full["pct"]
            hover_full = (
                f"{legend_title}=%{{x}}<br>"
                f"Full Share=%{{y:.1%}}<br>"
                f"Count=%{{customdata}}<extra></extra>"
            )
            combined_data = list(zip(c_primary["count"], c_full["pct"]))
            hover_primary = (
                f"{legend_title}=%{{x}}<br>"
                f"Subset Share=%{{y:.1%}}<br>"
                f"Full Share=%{{customdata[1]:.1%}}<br>"
                f"Count=%{{customdata[0]}}<extra></extra>"
            )
            customdata_primary = combined_data
        else:
            hover_primary = (
                f"{legend_title}=%{{x}}<br>"
                f"Share=%{{y:.1%}}<br>"
                f"Count=%{{customdata}}<extra></extra>"
            )
            customdata_primary = c_primary["count"]

    # Background (Full) only when filtered
    if has_filter and c_full is not None:
        fig.add_trace(go.Bar(
            x=x_full, y=y_full, orientation=orientation,
            name="Full Dataset",
            marker=dict(color="rgba(200, 200, 200, 1)", line=BAR_BORDER),
            width=0.7,
            customdata=c_full["count"],
            hovertemplate=hover_full,
        ))
        primary_name = "Filtered"
        primary_width = 0.4
        showlegend = True
    else:
        primary_name = "Full Dataset"
        primary_width = 0.7
        showlegend = False  # cleaner when only one series

    fig.add_trace(go.Bar(
        x=x_primary, y=y_primary, orientation=orientation,
        name=primary_name,
        marker=dict(color=bar_colors, line=BAR_BORDER),
        width=primary_width,
        text=[f"{v:.1%}" for v in c_primary["pct"]],
        textposition="auto",
        customdata=customdata_primary,
        hovertemplate=hover_primary,
    ))

    # Axes titles & pct formatting
    if orientation == "h":
        fig.update_xaxes(tickformat=tick_format, title_text="Share", rangemode="tozero")
        fig.update_yaxes(title_text=legend_title, automargin=True)
    else:
        fig.update_yaxes(tickformat=tick_format, title_text="Share", rangemode="tozero")
        fig.update_xaxes(title_text=legend_title, automargin=True)

    fig.update_layout(barmode="overlay", legend_title_text=legend_title)
    apply_layout(fig, title=title, showlegend=showlegend)
    return fig


# ---------- FIGURES ----------

def fig_age(dff: pd.DataFrame, df_full: pd.DataFrame, palette: Sequence[str]) -> go.Figure:
    order = ["18-24", "25-34", "35-44", "45-54", "55-64", "65-75", "76-100"]
    scale = SEQUENTIAL_GREYS if _is_grayscale_theme(palette) else SCHEMEBLUES_5
    age_colors = color_map(order, scale)
    return _create_overlay_bar(
        dff, df_full,
        col="age_bucket",
        title="<b>Age Groups</b>",
        legend_title="Age Group",
        palette=palette,
        custom_order=order,
        orientation="v",
        custom_colors=age_colors,
    )


def fig_gender(dff: pd.DataFrame, df_full: pd.DataFrame, palette: Sequence[str]) -> go.Figure:
    order = ["Male", "Female", "Other"]
    if "Gender" not in dff.columns:
        return no_data_figure("<b>Gender</b>", "No data for Gender")

    c = _counts(dff, "Gender", order=order, add_pct=True)

    # Blue/Orange/Black unless grayscale theme
    if _is_grayscale_theme(palette):
        gender_palette = list(palette) if palette else ["#111111", "#777777", "#DDDDDD"]
    else:
        gender_palette = [SCHEME_CATEGORY10[0], SCHEME_CATEGORY10[1], "#000000"]

    fig = px.pie(
        c,
        names="Gender",
        values="count",
        title="<b>Gender</b>",
        color="Gender",
        color_discrete_map=color_map(order, gender_palette),
        hole=0.45,
    )
    fig.update_traces(
        textinfo="label+percent",
        hovertemplate="Gender=%{label}<br>Count=%{value}<br>%{percent}<extra></extra>",
        sort=False,
        marker_line_color="white",
        marker_line_width=1,
    )
    apply_layout(fig, "<b>Gender</b>", showlegend=True)
    return fig


def fig_departments(dff: pd.DataFrame, df_full: pd.DataFrame, palette: Sequence[str]) -> go.Figure:
    order = ["Sales", "R&D", "Operations", "Staff functions", "Management", "Production"]
    palette = _apply_category10_blue_orange(palette)
    dept_colors = color_map(order, palette)
    return _create_overlay_bar(
        dff, df_full,
        col="departments",
        title="<b>Department Answers</b>",
        legend_title="Department",
        palette=palette,
        custom_order=order,
        orientation="v",
        custom_colors=dept_colors,
    )


def fig_benefits(dff: pd.DataFrame, df_full: pd.DataFrame, palette: Sequence[str]) -> go.Figure:
    return _create_overlay_bar(dff, df_full, "benefits", "<b>Benefits</b>", "Benefits", palette)


def fig_mental_health_consequence(dff: pd.DataFrame, df_full: pd.DataFrame, palette: Sequence[str]) -> go.Figure:
    return _create_overlay_bar(
        dff, df_full, "mental_health_consequence",
        "<b>Mental Health Consequence</b>", "Consequence", palette
    )


def fig_phys_health_consequence(dff: pd.DataFrame, df_full: pd.DataFrame, palette: Sequence[str]) -> go.Figure:
    return _create_overlay_bar(
        dff, df_full, "phys_health_consequence",
        "<b>Physical Health Consequence</b>", "Consequence", palette
    )


def fig_mental_vs_physical(dff: pd.DataFrame, df_full: pd.DataFrame, palette: Sequence[str]) -> go.Figure:
    return _create_overlay_bar(
        dff, df_full, "mental_vs_physical",
        "<b>Mental vs Physical</b>", "Response", palette
    )


def fig_care_options(dff: pd.DataFrame, df_full: pd.DataFrame, palette: Sequence[str]) -> go.Figure:
    return _create_overlay_bar(
        dff, df_full, "care_options",
        "<b>Care Options</b>", "Care Options", palette
    )


def fig_supervisor(dff: pd.DataFrame, df_full: pd.DataFrame, palette: Sequence[str]) -> go.Figure:
    return _create_overlay_bar(
        dff, df_full, "supervisor",
        "<b>Supervisor</b>", "Supervisor", palette
    )


def fig_work_interfere(dff: pd.DataFrame, df_full: pd.DataFrame, palette: Sequence[str]) -> go.Figure:
    order = ["Never", "Rarely", "Sometimes", "Often"]
    if _is_grayscale_theme(palette):
        wi_colors = color_map(order, list(palette))
    else:
        wi_colors = color_map(order, SEQUENTIAL_REDS)
    return _create_overlay_bar(
        dff, df_full,
        col="work_interfere",
        title="<b>Work Interference</b>",
        legend_title="Impact Frequency",
        palette=palette,
        custom_order=order,
        orientation="v",
        custom_colors=wi_colors,
    )


def fig_resource_flow(
    dff: pd.DataFrame,
    df_full: pd.DataFrame,
    palette: Sequence[str],
    *,
    sample_size: Optional[int] = None,
    seed: int = 42,
) -> go.Figure:
    """
    Parallel categories flow: Benefits -> Care Options -> Work Interference.

    Optional sampling to keep the browser responsive for huge datasets.
    Default sample_size=None preserves original behavior (no sampling).
    """
    required = ["benefits", "care_options", "work_interfere"]
    missing = [c for c in required if c not in dff.columns]
    if missing:
        return no_data_figure("<b>Resource Flow: Benefits -> Knowledge -> Impact</b>",
                              f"Missing columns: {', '.join(missing)}")

    clean_df = dff.dropna(subset=required)
    if clean_df.empty:
        return no_data_figure("<b>Resource Flow: Benefits -> Knowledge -> Impact</b>", "No data for Resource Flow")

    if sample_size is not None and len(clean_df) > sample_size:
        clean_df = clean_df.sample(n=sample_size, random_state=seed)

    total = len(clean_df)

    # Vectorized display labels (category pct within the sampled/cleaned set)
    ben_counts = clean_df["benefits"].value_counts(dropna=False)
    care_counts = clean_df["care_options"].value_counts(dropna=False)
    work_counts = clean_df["work_interfere"].value_counts(dropna=False)

    ben_map = {k: f"{k} (Ben: {ben_counts[k]/total:.0%})" for k in ben_counts.index}
    care_map = {k: f"{k} (Care: {care_counts[k]/total:.0%})" for k in care_counts.index}
    work_map = {k: f"{k} (Work: {work_counts[k]/total:.0%})" for k in work_counts.index}

    clean_df = clean_df.assign(
        Benefits_Disp=clean_df["benefits"].map(ben_map),
        Care_Disp=clean_df["care_options"].map(care_map),
        Work_Disp=clean_df["work_interfere"].map(work_map),
    )

    benefits_order_raw = ["Yes", "No", "Don't know"]
    care_order_raw = ["Yes", "No", "Not sure"]
    work_order_raw = ["Never", "Rarely", "Sometimes", "Often"]

    def _order_display(series_disp: pd.Series, raw_order: Sequence[str]) -> List[str]:
        raw_to_disp = {str(s).split(" (")[0]: str(s) for s in series_disp.dropna().unique()}
        ordered = [raw_to_disp[r] for r in raw_order if r in raw_to_disp]
        remaining = [str(x) for x in series_disp.dropna().unique() if str(x) not in ordered]
        return ordered + remaining

    benefits_disp_order = _order_display(clean_df["Benefits_Disp"], benefits_order_raw)
    care_disp_order = _order_display(clean_df["Care_Disp"], care_order_raw)
    work_disp_order = _order_display(clean_df["Work_Disp"], work_order_raw)

    clean_df["Benefits_Disp"] = pd.Categorical(clean_df["Benefits_Disp"], categories=benefits_disp_order, ordered=True)
    clean_df["Care_Disp"] = pd.Categorical(clean_df["Care_Disp"], categories=care_disp_order, ordered=True)
    clean_df["Work_Disp"] = pd.Categorical(clean_df["Work_Disp"], categories=work_disp_order, ordered=True)

    clean_df["benefits_color_code"] = clean_df["benefits"].map({"Yes": 0, "No": 1, "Don't know": 2}).fillna(2)

    scale = FLOW_COLORSCALE_GRAY if _is_grayscale_theme(palette) else FLOW_COLORSCALE

    fig = px.parallel_categories(
        clean_df,
        dimensions=["Benefits_Disp", "Care_Disp", "Work_Disp"],
        color="benefits_color_code",
        color_continuous_scale=scale,
        range_color=[0, 2],
        title="<b>Resource Flow: Benefits -> Knowledge -> Impact</b>",
        labels={"Benefits_Disp": "Benefits", "Care_Disp": "Care Options", "Work_Disp": "Work Interference"},
    )

    fig.update_traces(dimensions=[
        dict(values=clean_df["Benefits_Disp"], label="Benefits", categoryorder="array", categoryarray=benefits_disp_order),
        dict(values=clean_df["Care_Disp"], label="Care Options", categoryorder="array", categoryarray=care_disp_order),
        dict(values=clean_df["Work_Disp"], label="Work Interference", categoryorder="array", categoryarray=work_disp_order),
    ])

    fig.update_traces(labelfont=dict(size=16, color="black", family="Arial Black"),
                      tickfont=dict(size=14, color="black"))
    fig.update_layout(
        title_x=0.5,
        coloraxis_showscale=False,
        margin=dict(l=150, r=150, t=60, b=40),
        transition=DEFAULT_TRANSITION,
    )
    return fig


def fig_culture_heatmap(dff: pd.DataFrame, df_full: pd.DataFrame, palette: Sequence[str]) -> go.Figure:
    required = ["supervisor", "mental_health_consequence"]
    missing = [c for c in required if c not in dff.columns]
    if missing:
        return no_data_figure("<b>Culture Heatmap</b>", f"Missing columns: {', '.join(missing)}")
    if dff.empty:
        return no_data_figure("<b>Culture Heatmap</b>", "No data for Culture Heatmap")

    confusion_matrix = pd.crosstab(
        dff["supervisor"],
        dff["mental_health_consequence"],
        normalize="index",
    ).fillna(0)

    y_order = ["Yes", "Some of them", "No"]
    x_order = ["Yes", "Maybe", "No"]
    confusion_matrix = confusion_matrix.reindex(index=y_order, columns=x_order).fillna(0)

    scale = SEQUENTIAL_GREYS if _is_grayscale_theme(palette) else SCHEMEBLUES_5
    fig = px.imshow(
        confusion_matrix,
        text_auto=True,
        aspect="auto",
        title="<b>Culture Heatmap</b>",
        color_continuous_scale=scale,
    )
    fig.update_traces(texttemplate="%{z:.1%}")
    fig.update_layout(title_x=0.5, xaxis_title="Consequence", yaxis_title="Support from supervisor",
                      margin=DEFAULT_MARGIN, transition=DEFAULT_TRANSITION)
    return fig


def fig_stigma_check(dff: pd.DataFrame, df_full: pd.DataFrame, palette: Sequence[str]) -> go.Figure:
    required = ["Gender", "mental_vs_physical"]
    missing = [c for c in required if c not in dff.columns]
    if missing:
        return no_data_figure("<b>Stigma Check: Response by Gender</b>", f"Missing columns: {', '.join(missing)}")
    if dff.empty:
        return no_data_figure("<b>Stigma Check: Response by Gender</b>", "No data for Stigma Check")

    c = dff.groupby(["Gender", "mental_vs_physical"]).size().reset_index(name="count")
    c["total"] = c.groupby("Gender")["count"].transform("sum")
    c["pct"] = c["count"] / c["total"]

    response_order = ["Yes", "No", "Don't know"]
    gender_order = ["Male", "Female", "Other"]

    # --- Theme-aware colors ---
    if _is_grayscale_theme(palette):
        # Grayscale: keep semantic ordering (Yes darkest, No mid, Don't know lightest)
        # You can swap these if you prefer opposite semantics.
        gray_dark = palette[0] if len(palette) > 0 else "#111111"
        gray_mid = palette[1] if len(palette) > 1 else "#777777"
        gray_light = palette[2] if len(palette) > 2 else "#DDDDDD"

        stigma_map = {
            "Yes": gray_dark,
            "No": gray_mid,
            "Don't know": gray_light,
            "Maybe": gray_light,
            "Not sure": gray_light,
        }
    else:
        # Color theme: Blue/Orange/Black (your existing semantics)
        stigma_map = {
            "Yes": SCHEME_CATEGORY10[0],
            "No": SCHEME_CATEGORY10[1],
            "Don't know": "#000000",
            "Maybe": "#000000",
            "Not sure": "#000000",
        }

    fig = px.bar(
        c,
        y="Gender",
        x="pct",
        color="mental_vs_physical",
        barmode="stack",
        title="<b>Stigma Check: Response by Gender</b>",
        color_discrete_map=stigma_map,
        category_orders={"mental_vs_physical": response_order, "Gender": gender_order},
        orientation="h",
        text="pct",
    )

    fig.update_layout(
        xaxis_tickformat=".0%",
        xaxis_title="Percentage Share",
        yaxis_title="Gender",
        title_x=0.5,
        legend_title="Mental vs Physical",
        legend=dict(orientation="h", x=0.5, xanchor="center", y=-0.2, yanchor="top"),
        margin=DEFAULT_MARGIN,
        transition=DEFAULT_TRANSITION,
    )

    fig.update_traces(
        texttemplate="%{x:.1%}",
        hovertemplate="Gender=%{y}<br>Response=%{legendgroup}<br>Share=%{x:.1%}<br>Count=%{customdata[0]}<extra></extra>",
        customdata=c[["count"]],
        marker_line_color="white",      # keeps segments separated in both themes
        marker_line_width=0.6,
    )

    # --- Readable text on dark segments ---
    # For grayscale: dark segments likely "Yes" (and sometimes "No" if mid is still dark).
    # For color theme: dark segments are the black ones ("Don't know"/Maybe/Not sure).
    if _is_grayscale_theme(palette):
        # Make text white on the darkest (and optionally mid) segments
        darkish = {"yes"}
        mid_maybe = {"no"}  # if you want "No" white too, keep; otherwise remove
        for tr in fig.data:
            name = (tr.name or "").strip().lower()
            if name in darkish or name in mid_maybe:
                tr.update(textfont=dict(color="white"))
            else:
                tr.update(textfont=dict(color="black"))
    else:
        dark_labels = {"don't know", "maybe", "not sure"}
        for tr in fig.data:
            name = (tr.name or "").strip().lower()
            if name in dark_labels:
                tr.update(textfont=dict(color="white"))

    return fig


    # Correct Plotly API usage: Bar traces use `textfont=dict(color=...)`, not `textfont_color`
    dark_labels = {"don't know", "maybe", "not sure"}
    for tr in fig.data:
        name = (tr.name or "").strip().lower()
        if name in dark_labels:
            tr.update(textfont=dict(color="white"))

    return fig
