import pandas as pd
from dash import Dash, html, dcc, Input, Output, State, callback_context, ALL
import json

# ---------- LOAD FIGURES ----------
from _figures import *

# ---------- LOAD DATA ----------
df = pd.read_csv("clean_data_new.csv")

# ---------- CONFIGURATION ----------
FILTER_CONFIG = [
    ("Age Group", "age_bucket", "g_age"),
    ("Gender", "Gender", "g_gender"),
    ("Department", "departments", "g_departments"),
    ("Benefits", "benefits", "g_benefits"),
    ("Care Options", "care_options", "g_care"),
    ("Supervisor", "supervisor", "g_supervisor"),
    ("Mental Health Consequence", "mental_health_consequence", "g_consequences"),
    ("Physical Health Consequence", "phys_health_consequence", "g_phys_health"),
    ("Mental vs Physical", "mental_vs_physical", "g_mental_phys"),
    ("Work Interference", "work_interfere", "g_work_int")
]

# ---------- DESCRIPTIONS ----------
DESCRIPTIONS = {
  "g_age": "Distribution of employees across age ranges to identify demographic prominence.",
  "g_gender": "Gender distribution.",
  "g_departments": "Response rate by department.",
  "g_flow": "<Visualizes the relationship between benefit access, option awareness, and work interference.",
  "g_heat": "The correlation between willingness to speak with supervisors and fear of negative repercussions.",
  "g_work_int": "Gender-based comparison of perceived parity between mental and physical health support.",
  "g_stigma": "<b>Stigma & Equality Check (Plan D):</b> Compares mental vs physical health perception.",
  "g_benefits": "Employee awareness regarding the availability of employer-provided mental health benefits.",
  "g_care_options": "Employee knowledge concerning specific mental health care options provided.",
  "g_supervisor": "Willingness of employees to discuss mental health issues with their direct supervisor.",
  "g_consequences": "Perceptions regarding negative consequences for discussing mental health with the employer.",
  "g_phys_health": "Perceptions regarding negative consequences for discussing physical health with the employer.",
  "g_mental_phys": "Employee perceptions on whether mental health is treated with the same seriousness as physical health.",
  "g_care": "Employee knowledge concerning specific mental health care options provided."
}

CB = ["#4E79A7", "#F28E2B", "#000000", "#E15759", "#9D9D9D", "#F324C9"]
GS = ["#111111", "#444444", "#777777", "#AAAAAA", "#DDDDDD"]

# ---------- STYLES FOR ANIMATIONS ----------
STYLE_VISIBLE = {
    "maxHeight": "2000px", "opacity": "1", "overflow": "hidden",
    "transition": "max-height 0.6s ease-in-out, opacity 0.6s ease-in-out", "marginBottom": "20px"
}
STYLE_HIDDEN = {
    "maxHeight": "0px", "opacity": "0", "overflow": "hidden",
    "transition": "max-height 0.4s cubic-bezier(0, 1, 0, 1), opacity 0.4s ease-out", "marginBottom": "0px"
}

def apply_filters(df_in, sel):
    dff = df_in
    for col, chosen_list in sel.items():
        if chosen_list:
            dff = dff[dff[col].isin(chosen_list)]
    return dff

app = Dash(__name__)

VISUALS = [
    ("Age", "g_age"), ("Gender", "g_gender"), ("Departments", "g_departments"),
    ("Resource Flow (A)", "g_flow"), ("Culture Heatmap (B)", "g_heat"),     
    ("Impact: Work Int (C)", "g_work_int"), ("Stigma Check (D)", "g_stigma"),
    ("Benefits", "g_benefits"), ("Care Options", "g_care"), ("Supervisor", "g_supervisor"),
    ("Consequences", "g_consequences"), ("Physical Health", "g_phys_health"), ("Mental vs Physical", "g_mental_phys")
]
ALL_GIDS = [gid for _, gid in VISUALS]

def wrap(graph, gid, wrap_id):
    desc_text = DESCRIPTIONS.get(gid, "No description available.")
    return html.Div([
        html.Div([
            graph,
            html.Div("Information", id={"type": "desc_btn", "index": gid}, n_clicks=0,
                style={"cursor": "pointer", "color": "#000000", "fontSize": "14px", "textAlign": "right", "marginTop": "5px", "marginBottom": "5px", "fontWeight": "bold", "textDecoration": "underline"}),
            html.Div(dcc.Markdown(desc_text, dangerously_allow_html=True), id={"type": "desc_box", "index": gid},
                style={"maxHeight": "0px", "overflow": "hidden", "opacity": "0", "backgroundColor": "#f9f9f9", "padding": "0px 10px", "borderRadius": "8px", "fontSize": "13px", "color": "#333", "border": "none", "transition": "all 0.4s ease"})
        ], style={"border": "1px solid #e0e0e0", "borderRadius": "16px", "padding": "16px", "backgroundColor": "#E6F2FF", "boxShadow": "0 4px 6px rgba(0,0,0,0.05)"}),
    ], id=wrap_id, style={"display": "block"})

app.layout = html.Div([
    dcc.Store(id="sel", data={col: [] for _, col, _ in FILTER_CONFIG}),
    dcc.Store(id="theme", data="color"),
    # Default State Stores (True = Open)
    dcc.Store(id="is_pos_open", data=True),
    dcc.Store(id="is_neg_open", data=True),
    dcc.Store(id="is_af_open", data=True),
    dcc.Store(id="is_sv_open", data=True),
    dcc.Store(id="is_df_open", data=True),

    html.Div([
        html.H1("WorkHealth Analytics Tool-1 (WHAT-1) ", style={"textAlign": "center", "marginBottom": "8px", "marginTop": "0"}),
        html.Div("ROI, Culture, and Stigma Analysis", style={"textAlign": "center", "fontSize": "16px", "color": "#666"}),
    ], style={"border": "1px solid #e0e0e0", "borderRadius": "16px", "padding": "24px", "backgroundColor": "#E6F2FF", "boxShadow": "0 4px 6px rgba(0,0,0,0.05)", "marginBottom": "20px"}),

    html.Div([
        # Sidebar
        html.Div([
            # KPI
            html.Div([
                html.Div("Total shown", style={"fontSize": "12px", "color": "#666"}),
                html.Div(id="kpi_total", style={"fontSize": "32px", "fontWeight": "700", "lineHeight": "1.2"}),
                html.Div(id="kpi_pct", style={"fontSize": "14px", "color": "#888", "marginTop": "4px"}),
            ], style={"border": "1px solid #e0e0e0", "borderRadius": "16px", "padding": "16px", "backgroundColor": "white", "boxShadow": "0 4px 6px rgba(0,0,0,0.05)", "textAlign": "center", "marginBottom": "20px"}),

            html.Div([
                html.Button("Reset filters", id="reset", n_clicks=0, style={"width": "100%", "marginBottom": "8px"}),
                html.Button("Grayscale", id="toggle_gray", n_clicks=0, style={"width": "100%"}),
            ], style={"marginBottom": "20px"}),
            
            # Active Filters
            html.Div([
                html.Div([
                    html.Div("Active filters", style={"fontSize": "14px", "fontWeight": "bold", "color": "black"}),
                    html.Div(id="icon_af", children="▼", style={"fontSize": "14px", "color": "#666", "cursor": "pointer"})
                ], id="btn_toggle_af", n_clicks=0, style={"display": "flex", "justifyContent": "space-between", "alignItems": "center", "cursor": "pointer", "marginBottom": "6px", "userSelect": "none"}),
                html.Div(id="container_af", children=[
                    html.Div(id="active_filters", style={"display": "flex", "flexWrap": "wrap", "gap": "8px"}),
                ], style=STYLE_VISIBLE)
            ]),
            
            # Show Visuals
            html.Div([
                html.Div([
                    html.Div("Show visuals", style={"fontSize": "14px", "fontWeight": "bold", "color": "black"}),
                    html.Div(id="icon_sv", children="▼", style={"fontSize": "14px", "color": "#666", "cursor": "pointer"})
                ], id="btn_toggle_sv", n_clicks=0, style={"display": "flex", "justifyContent": "space-between", "alignItems": "center", "cursor": "pointer", "marginBottom": "6px", "userSelect": "none"}),
                html.Div(id="container_sv", children=[
                    dcc.Checklist(id="select_all_visuals", options=[{"label": " Select All", "value": "ALL"}], value=["ALL"], style={"marginBottom": "5px", "fontSize": "14px", "fontWeight": "bold"}),
                    dcc.Dropdown(id="show_visuals", options=[{"label": name, "value": gid} for name, gid in VISUALS], value=ALL_GIDS, multi=True, placeholder="Select visuals...", style={"fontSize": "13px"}),
                ], style=STYLE_VISIBLE)
            ]),

            # Detailed Filters
            html.Div([
                html.Div([
                    html.Div("Detailed Filters", style={"fontSize": "14px", "fontWeight": "bold", "color": "black"}),
                    html.Div(id="icon_df", children="▼", style={"fontSize": "14px", "color": "#666", "cursor": "pointer"})
                ], id="btn_toggle_df", n_clicks=0, style={"display": "flex", "justifyContent": "space-between", "alignItems": "center", "cursor": "pointer", "marginBottom": "6px", "userSelect": "none", "borderBottom": "1px solid #ccc", "paddingBottom": "5px"}),
                html.Div(id="container_df", children=[
                    html.Div([
                        html.Div([
                            html.Div(label, style={"fontSize": "12px", "fontWeight": "bold", "marginBottom": "2px", "color": "#444"}),
                            dcc.Dropdown(
                                id={"type": "filter_dropdown", "col": col},
                                options=[{"label": str(x), "value": x} for x in sorted(df[col].dropna().unique())],
                                value=[],
                                multi=True,
                                placeholder=f"Select {label}...",
                                style={"fontSize": "12px", "marginBottom": "12px"}
                            )
                        ]) for label, col, _ in FILTER_CONFIG
                    ])
                ], style=STYLE_VISIBLE)
            ]),

        ], style={"width": "240px", "flexShrink": 0, "marginRight": "20px", "border": "1px solid #e0e0e0", "borderRadius": "16px", "padding": "16px", "backgroundColor": "#E6F2FF", "boxShadow": "0 4px 6px rgba(0,0,0,0.05)", "position": "sticky", "top": "20px", "alignSelf": "flex-start", "maxHeight": "calc(100vh - 40px)", "overflowY": "auto"}),

        # Main Content
        html.Div([
            html.Div([html.H3("Context: Demographics", style={"marginTop": "0", "marginBottom": "24px", "color": "#333", "textAlign": "center", "fontSize": "28px", "fontWeight": "bold"}),
                html.Div([wrap(dcc.Graph(id="g_age"), "g_age", "wrap_g_age"), wrap(dcc.Graph(id="g_gender"), "g_gender", "wrap_g_gender"), wrap(dcc.Graph(id="g_departments"), "g_departments", "wrap_g_departments")], style={"display": "grid", "gridTemplateColumns": "repeat(3, 1fr)", "gap": "24px"})
            ], style={"border": "1px solid #e0e0e0", "borderRadius": "16px", "padding": "40px", "marginBottom": "24px", "backgroundColor": "white", "boxShadow": "0 6px 12px rgba(0,0,0,0.1)"}),
            
            html.Div([
                html.Div([html.H3("Additional Information (Positive)", style={"margin": "0", "color": "#333", "fontSize": "28px", "fontWeight": "bold"}), html.Div(id="icon_pos", children="▼", style={"fontSize": "20px", "marginLeft": "10px", "color": "#666", "cursor": "pointer"})], id="btn_toggle_pos", n_clicks=0, style={"display": "flex", "alignItems": "center", "justifyContent": "center", "cursor": "pointer", "marginBottom": "24px", "userSelect": "none"}),
                html.Div([
                    html.Div([
                        wrap(dcc.Graph(id="g_benefits"), "g_benefits", "wrap_g_benefits"),
                        wrap(dcc.Graph(id="g_care"), "g_care", "wrap_g_care"),
                        wrap(dcc.Graph(id="g_supervisor"), "g_supervisor", "wrap_g_supervisor"),
                    ], style={"display": "grid", "gridTemplateColumns": "repeat(3, 1fr)", "gap": "24px"})
                ], id="container_pos", style=STYLE_VISIBLE)
            ], style={"border": "1px solid #e0e0e0", "borderRadius": "16px", "padding": "40px", "marginBottom": "24px", "backgroundColor": "white", "boxShadow": "0 6px 12px rgba(0,0,0,0.1)"}),

            html.Div([
                html.Div([html.H3("Additional Information (Negative)", style={"margin": "0", "color": "#333", "fontSize": "28px", "fontWeight": "bold"}), html.Div(id="icon_neg", children="▼", style={"fontSize": "20px", "marginLeft": "10px", "color": "#666", "cursor": "pointer"})], id="btn_toggle_neg", n_clicks=0, style={"display": "flex", "alignItems": "center", "justifyContent": "center", "cursor": "pointer", "marginBottom": "24px", "userSelect": "none"}),
                html.Div([
                    html.Div([
                        wrap(dcc.Graph(id="g_consequences"), "g_consequences", "wrap_g_consequences"),
                        wrap(dcc.Graph(id="g_phys_health"), "g_phys_health", "wrap_g_phys_health"),
                        wrap(dcc.Graph(id="g_mental_phys"), "g_mental_phys", "wrap_g_mental_phys"),
                    ], style={"display": "grid", "gridTemplateColumns": "repeat(3, 1fr)", "gap": "24px"})
                ], id="container_neg", style=STYLE_VISIBLE)
            ], style={"border": "1px solid #e0e0e0", "borderRadius": "16px", "padding": "40px", "marginBottom": "24px", "backgroundColor": "white", "boxShadow": "0 6px 12px rgba(0,0,0,0.1)"}),

            html.Div([
                html.H3("Business Insights", style={"marginTop": "0", "marginBottom": "24px", "color": "#333", "textAlign": "center", "fontSize": "28px", "fontWeight": "bold"}),
                html.Div([wrap(dcc.Graph(id="g_flow"), "g_flow", "wrap_g_flow")], style={"marginBottom": "24px"}),
                html.Div([wrap(dcc.Graph(id="g_heat"), "g_heat", "wrap_g_heat"), wrap(dcc.Graph(id="g_work_int"), "g_work_int", "wrap_g_work_int"), wrap(dcc.Graph(id="g_stigma"), "g_stigma", "wrap_g_stigma")], style={"display": "grid", "gridTemplateColumns": "repeat(3, 1fr)", "gap": "16px"})
            ], style={"border": "1px solid #e0e0e0", "borderRadius": "16px", "padding": "40px", "marginBottom": "24px", "backgroundColor": "white", "boxShadow": "0 6px 12px rgba(0,0,0,0.1)"}),
        ], style={"flex": "1", "display": "flex", "flexDirection": "column"}),
    ], style={"display": "flex", "alignItems": "flex-start"}),
], style={"padding": "16px", "fontFamily": "Arial, sans-serif"})

# ---------- CALLBACKS ----------

@app.callback(Output("theme", "data"), Input("toggle_gray", "n_clicks"), State("theme", "data"), prevent_initial_call=True)
def toggle_theme(n, theme): return "gray" if theme == "color" else "color"

# Sidebar Toggles with Smooth Transitions
@app.callback(Output("container_af", "style"), Output("icon_af", "children"), Output("is_af_open", "data"), Input("btn_toggle_af", "n_clicks"), State("is_af_open", "data"))
def toggle_af(n, is_open):
    if n: is_open = not is_open
    return (STYLE_VISIBLE if is_open else STYLE_HIDDEN, "▼" if is_open else "▶", is_open)

@app.callback(Output("container_sv", "style"), Output("icon_sv", "children"), Output("is_sv_open", "data"), Input("btn_toggle_sv", "n_clicks"), State("is_sv_open", "data"))
def toggle_sv(n, is_open):
    if n: is_open = not is_open
    return (STYLE_VISIBLE if is_open else STYLE_HIDDEN, "▼" if is_open else "▶", is_open)

@app.callback(Output("container_df", "style"), Output("icon_df", "children"), Output("is_df_open", "data"), Input("btn_toggle_df", "n_clicks"), State("is_df_open", "data"))
def toggle_df(n, is_open):
    if n: is_open = not is_open
    return (STYLE_VISIBLE if is_open else STYLE_HIDDEN, "▼" if is_open else "▶", is_open)

@app.callback(Output("container_pos", "style"), Output("icon_pos", "children"), Output("is_pos_open", "data"), Input("btn_toggle_pos", "n_clicks"), State("is_pos_open", "data"))
def toggle_pos(n, is_open):
    if n: is_open = not is_open
    return (STYLE_VISIBLE if is_open else STYLE_HIDDEN, "▼" if is_open else "▶", is_open)

@app.callback(Output("container_neg", "style"), Output("icon_neg", "children"), Output("is_neg_open", "data"), Input("btn_toggle_neg", "n_clicks"), State("is_neg_open", "data"))
def toggle_neg(n, is_open):
    if n: is_open = not is_open
    return (STYLE_VISIBLE if is_open else STYLE_HIDDEN, "▼" if is_open else "▶", is_open)

@app.callback(Output("select_all_visuals", "value"), Output("show_visuals", "value"), Input("select_all_visuals", "value"), Input("show_visuals", "value"))
def sync_select_all(select_all_val, dropdown_val):
    ctx = callback_context
    trigger = ctx.triggered_id if ctx.triggered else None
    all_gids = [gid for _, gid in VISUALS]
    if trigger == "select_all_visuals": return (["ALL"], all_gids) if "ALL" in (select_all_val or []) else ([], [])
    if trigger == "show_visuals": return (["ALL"], dropdown_val) if set(dropdown_val or []) == set(all_gids) else ([], dropdown_val)
    return ["ALL"], all_gids

@app.callback(Output({"type": "desc_box", "index": ALL}, "style"), Input({"type": "desc_btn", "index": ALL}, "n_clicks"), State({"type": "desc_box", "index": ALL}, "style"))
def toggle_descriptions(n_clicks, current_styles):
    ctx = callback_context
    if not ctx.triggered: return current_styles
    trig_id = json.loads(ctx.triggered[0]["prop_id"].split(".")[0])["index"]
    
    new_styles = []
    for out, style in zip(ctx.outputs_list, current_styles):
        if out['id']['index'] == trig_id:
            # Toggle Logic with Styles
            is_currently_hidden = style.get("maxHeight") == "0px" or style.get("display") == "none"
            if is_currently_hidden:
                new_styles.append({"maxHeight": "500px", "opacity": "1", "padding": "10px", "overflow": "hidden", "transition": "all 0.4s ease", "border": "1px solid #ccc", "marginTop": "5px"})
            else:
                new_styles.append({"maxHeight": "0px", "opacity": "0", "padding": "0px 10px", "overflow": "hidden", "transition": "all 0.4s ease", "border": "none", "marginTop": "0px"})
        else:
            new_styles.append(style)
    return new_styles

@app.callback(
    Output("wrap_g_age", "style"), Output("wrap_g_gender", "style"), Output("wrap_g_departments", "style"),
    Output("wrap_g_flow", "style"), Output("wrap_g_heat", "style"), Output("wrap_g_work_int", "style"), Output("wrap_g_stigma", "style"),
    Output("wrap_g_benefits", "style"), Output("wrap_g_consequences", "style"), Output("wrap_g_mental_phys", "style"),
    Output("wrap_g_care", "style"), Output("wrap_g_supervisor", "style"), Output("wrap_g_phys_health", "style"),
    Input("show_visuals", "value")
)
def toggle_visuals(selected):
    selected = set(selected or [])
    def sty(gid): return {"display": "block"} if gid in selected else {"display": "none"}
    return (sty("g_age"), sty("g_gender"), sty("g_departments"), sty("g_flow"), sty("g_heat"), sty("g_work_int"), sty("g_stigma"),
            sty("g_benefits"), sty("g_consequences"), sty("g_mental_phys"), sty("g_care"), sty("g_supervisor"), sty("g_phys_health"))

# ---------- UNIFIED FILTER CALLBACK ----------
@app.callback(
    Output("sel", "data"),
    [Output({"type": "filter_dropdown", "col": col}, "value") for _, col, _ in FILTER_CONFIG],
    [Input({"type": "filter_dropdown", "col": col}, "value") for _, col, _ in FILTER_CONFIG],
    Input("g_age", "clickData"), Input("g_gender", "clickData"), Input("g_departments", "clickData"),
    Input("g_benefits", "clickData"), Input("g_care", "clickData"), Input("g_supervisor", "clickData"),
    Input("g_consequences", "clickData"), Input("g_phys_health", "clickData"), Input("g_mental_phys", "clickData"),
    Input("g_work_int", "clickData"), Input("g_flow", "clickData"),
    Input({"type": "chip", "col": ALL, "val": ALL}, "n_clicks"), Input("reset", "n_clicks"),
    State("sel", "data"), prevent_initial_call=True
)
def update_selection_unified(*args):
    num_filters = len(FILTER_CONFIG)
    dropdown_values = args[:num_filters]
    graph_clicks = args[num_filters:num_filters+11]
    sel = dict(args[-1])
    ctx = callback_context
    if not ctx.triggered: return sel, *[sel[col] for _, col, _ in FILTER_CONFIG]
    trigger_id = ctx.triggered[0]["prop_id"].split(".")[0]
    
    if trigger_id == "reset":
        return {k: [] for k in sel}, *[[]]*num_filters

    if "chip" in trigger_id:
        try:
            trig_dict = json.loads(trigger_id)
            col_to_mod = trig_dict["col"]
            val_to_remove = trig_dict["val"]
            current_list = sel.get(col_to_mod, [])
            if val_to_remove in current_list:
                current_list.remove(val_to_remove)
                sel[col_to_mod] = current_list
        except: pass
        return sel, *[sel[col] for _, col, _ in FILTER_CONFIG]

    if "filter_dropdown" in trigger_id:
        try:
            changed_col = json.loads(trigger_id)["col"]
            for i, (_, col, _) in enumerate(FILTER_CONFIG):
                if col == changed_col:
                    sel[col] = dropdown_values[i]
                    break
        except: pass
        return sel, *[sel[col] for _, col, _ in FILTER_CONFIG]

    graph_map = [
        ("g_age", "age_bucket", False), ("g_gender", "Gender", False), ("g_departments", "departments", False),
        ("g_benefits", "benefits", True), ("g_care", "care_options", True), ("g_supervisor", "supervisor", True),
        ("g_consequences", "mental_health_consequence", True), ("g_phys_health", "phys_health_consequence", True), 
        ("g_mental_phys", "mental_vs_physical", True), ("g_work_int", "work_interfere", False),
        ("g_flow", "FLOW", False)
    ]
    
    for i, (gid, col, is_horz) in enumerate(graph_map):
        if gid == trigger_id:
            click_data = graph_clicks[i]
            if click_data:
                pt = click_data["points"][0]
                val = None
                
                if gid == "g_flow":
                    if "label" in pt:
                        raw_val = pt["label"]
                        clean_val = raw_val.split(" (")[0]
                        if "(Ben:" in raw_val: col, val = "benefits", clean_val
                        elif "(Care:" in raw_val: col, val = "care_options", clean_val
                        elif "(Work:" in raw_val: col, val = "work_interfere", clean_val
                elif gid == "g_gender":
                    val = pt.get("label")
                else:
                    val = pt.get("y") if is_horz else pt.get("x")
                
                if val is not None:
                    current_list = sel.get(col, []) or []
                    if val in current_list:
                        current_list.remove(val)
                    else:
                        current_list.append(val)
                    sel[col] = current_list
            break
            
    return sel, *[sel[col] for _, col, _ in FILTER_CONFIG]

@app.callback(
    Output("kpi_total", "children"), Output("kpi_pct", "children"), 
    Output("g_age", "figure"), Output("g_gender", "figure"), Output("g_departments", "figure"),
    Output("g_flow", "figure"), Output("g_heat", "figure"), Output("g_work_int", "figure"), Output("g_stigma", "figure"),
    Output("g_benefits", "figure"), Output("g_consequences", "figure"), Output("g_mental_phys", "figure"), 
    Output("g_care", "figure"), Output("g_supervisor", "figure"), Output("g_phys_health", "figure"),
    Input("sel", "data"), Input("theme", "data")
)
def update_figs(sel, theme):
    dff = apply_filters(df, sel)
    palette = GS if theme == "gray" else CB
    
    total_count, filtered_count = len(df), len(dff)
    pct = (filtered_count / total_count * 100) if total_count > 0 else 0
    
    figs = [
        fig_age(dff, df, palette), fig_gender(dff, df, palette), fig_departments(dff, df, palette),
        fig_resource_flow(dff, df, palette), fig_culture_heatmap(dff, df, palette),
        fig_work_interfere(dff, df, palette), fig_stigma_check(dff, df, palette),
        fig_benefits(dff, df, palette), fig_mental_health_consequence(dff, df, palette), 
        fig_mental_vs_physical(dff, df, palette), fig_care_options(dff, df, palette), fig_supervisor(dff, df, palette),
        fig_phys_health_consequence(dff, df, palette)
    ]
    
    # Cleaned up: No more disabling animation for the first figure.
    # All figures now use the internal transition settings from _figures.py
    
    return [f"{filtered_count:,}", f"({pct:.1f}%)"] + figs

@app.callback(Output("active_filters", "children"), Input("sel", "data"))
def render_active_filters(sel):
    chips = []
    for col, values in sel.items():
        if values:
            for val in values:
                chips.append(html.Button(f"{col}: {val}  ×", id={"type": "chip", "col": col, "val": val}, n_clicks=0, style={"border": "1px solid #000", "borderRadius": "999px", "padding": "6px 10px", "background": "white", "cursor": "pointer", "fontSize": "14px", "fontWeight": "bold", "color": "black"}))
    return chips if chips else [html.Div("None", style={"fontSize": "14px", "fontWeight": "bold", "color": "black"})]

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8051, debug=True)