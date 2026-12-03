import sqlite3
import pandas as pd
import plotly.graph_objects as go
from dash import Dash, dcc, html, Input, Output, callback
import dash_bootstrap_components as dbc
from datetime import datetime
from dark_ship_detector import get_dark_ships, get_active_vessels, get_vessel_trail
from alerts import check_and_alert

MAP_STYLE = "open-street-map"

app = Dash(__name__, external_stylesheets=[dbc.themes.DARKLY], title="LMI Dark Ship Detector")

app.layout = dbc.Container([
    dbc.Row([
        dbc.Col([
            html.H2("🛰 LMI Dark Ship Detector", className="text-white mt-3 mb-0"),
            html.Small("Live Maritime Intelligence | Irish Waters & NE Atlantic", className="text-muted"),
        ], width=8),
        dbc.Col([html.Div(id="last-updated", className="text-muted text-end mt-3")], width=4),
    ], className="mb-3"),
    dbc.Row([
        dbc.Col(dbc.Card([dbc.CardBody([html.H4(id="stat-active", className="text-success mb-0"), html.Small("Active Vessels", className="text-muted")])], color="dark", outline=True), width=4),
        dbc.Col(dbc.Card([dbc.CardBody([html.H4(id="stat-dark", className="text-danger mb-0"), html.Small("Dark Ships Detected", className="text-muted")])], color="dark", outline=True), width=4),
        dbc.Col(dbc.Card([dbc.CardBody([html.H4(id="stat-total", className="text-info mb-0"), html.Small("Total Vessels in DB", className="text-muted")])], color="dark", outline=True), width=4),
    ], className="mb-3"),
    dbc.Row([
        dbc.Col([dcc.Graph(id="vessel-map", style={"height": "600px"})], width=8),
        dbc.Col([
            html.H5("⚠ Dark Ship Alerts", className="text-danger"),
            html.Hr(className="border-danger"),
            html.Div(id="alert-panel", style={"height": "560px", "overflowY": "auto"})
        ], width=4),
    ]),
    dcc.Interval(id="refresh", interval=30 * 1000, n_intervals=0),
], fluid=True, style={"backgroundColor": "#1a1a2e", "minHeight": "100vh"})

@callback(
    Output("vessel-map", "figure"),
    Output("alert-panel", "children"),
    Output("stat-active", "children"),
    Output("stat-dark", "children"),
    Output("stat-total", "children"),
    Output("last-updated", "children"),
    Input("refresh", "n_intervals"),
)
def update_dashboard(_):
    active_vessels = get_active_vessels()
    dark_ships = get_dark_ships(threshold_minutes=10)
    if dark_ships:
        check_and_alert(dark_ships)
    fig = go.Figure()
    if active_vessels:
        df = pd.DataFrame(active_vessels)
        fig.add_trace(go.Scattermapbox(
            lat=df["lat"], lon=df["lon"],
            mode="markers",
            marker=dict(size=8, color="#00ff88", opacity=0.8),
            text=df.apply(lambda r: f"<b>{r['vessel_name']}</b><br>MMSI: {r['mmsi']}<br>Speed: {r['speed']} kn | Course: {r['course']}°<br>Last seen: {r['last_seen']} UTC", axis=1),
            hoverinfo="text",
            name="Active Vessels",
        ))
    for ship in dark_ships:
        trail = get_vessel_trail(ship["mmsi"])
        if len(trail) >= 2:
            fig.add_trace(go.Scattermapbox(
                lat=[p[0] for p in trail], lon=[p[1] for p in trail],
                mode="lines", line=dict(color="#ff4444", width=2),
                opacity=0.5, hoverinfo="skip", showlegend=False,
            ))
        fig.add_trace(go.Scattermapbox(
            lat=[ship["lat"]], lon=[ship["lon"]],
            mode="markers",
            marker=dict(size=14, color="#ff0000", opacity=1.0),
            text=f"<b>⚠ DARK SHIP</b><br><b>{ship['vessel_name']}</b><br>MMSI: {ship['mmsi']}<br>Silent: {ship['silence_mins']} minutes",
            hoverinfo="text",
            showlegend=False,
        ))
    fig.update_layout(
        mapbox=dict(style=MAP_STYLE, center=dict(lat=52.5, lon=-6.0), zoom=5),
        margin=dict(l=0, r=0, t=0, b=0),
        paper_bgcolor="#1a1a2e",
        legend=dict(bgcolor="#1a1a2e", font=dict(color="white"), x=0.01, y=0.99),
    )
    if not dark_ships:
        alert_cards = [html.P("No dark ships detected. All vessels transmitting.", className="text-success")]
    else:
        alert_cards = []
        for ship in dark_ships[:20]:
            alert_cards.append(dbc.Card([dbc.CardBody([
                html.H6(f"⚠ {ship['vessel_name']}", className="text-danger mb-1"),
                html.Small([
                    html.Span(f"MMSI: {ship['mmsi']}", className="text-muted"), html.Br(),
                    html.Span(f"Last pos: {ship['lat']:.4f}°, {ship['lon']:.4f}°", className="text-muted"), html.Br(),
                    html.Span(f"Speed: {ship['speed']} kn | Course: {ship['course']}°", className="text-muted"), html.Br(),
                    html.Span("Silent: ", className="text-warning"),
                    html.Span(f"{ship['silence_mins']} min", className="text-danger fw-bold"), html.Br(),
                    html.Span("🚀 Possibly achieved antigravity", className="text-info fst-italic") if ship['silence_mins'] > 60 else html.Span(""),
                ])
            ])], color="danger", outline=True, className="mb-2"))
    conn = sqlite3.connect("ais_data.db")
    total = conn.execute("SELECT COUNT(DISTINCT mmsi) FROM vessel_positions").fetchone()[0]
    conn.close()
    return (fig, alert_cards, str(len(active_vessels)), str(len(dark_ships)), str(total),
            f"Last updated: {datetime.utcnow().strftime('%H:%M:%S UTC')}")

if __name__ == "__main__":
    print("\n[LMI] Starting dashboard → http://127.0.0.1:8050\n")
    app.run(debug=False)
