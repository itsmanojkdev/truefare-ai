import os
import time
import random
import subprocess
from datetime import datetime, timedelta

import pandas as pd
import gradio as gr
import psutil
import torch
import plotly.express as px


DATA_PATH = "data/generated_flights.csv"

AIRLINES = [
    "IndiGo", "Air India", "Emirates", "Etihad", "Qatar Airways",
    "Vistara", "Air India Express", "SpiceJet", "Singapore Airlines",
    "Thai Airways", "Lufthansa", "British Airways", "Air France",
    "Turkish Airlines", "Oman Air", "FlyDubai", "Air Arabia"
]

ROUTES = [
    ("Kolkata", "Dubai", "CCU", "DXB", 18000, 26000, 5.5),
    ("Kolkata", "Bangkok", "CCU", "BKK", 12000, 22000, 3.2),
    ("Kolkata", "Singapore", "CCU", "SIN", 16000, 28000, 4.3),
    ("Delhi", "Dubai", "DEL", "DXB", 15000, 24000, 4.0),
    ("Delhi", "London", "DEL", "LHR", 42000, 78000, 9.5),
    ("Delhi", "Toronto", "DEL", "YYZ", 65000, 115000, 16.0),
    ("Mumbai", "Dubai", "BOM", "DXB", 13000, 23000, 3.3),
    ("Mumbai", "Singapore", "BOM", "SIN", 18000, 33000, 5.5),
    ("Mumbai", "Paris", "BOM", "CDG", 43000, 85000, 10.0),
    ("Bengaluru", "Dubai", "BLR", "DXB", 17000, 29000, 4.2),
    ("Bengaluru", "New York", "BLR", "JFK", 70000, 135000, 18.0),
    ("Chennai", "Doha", "MAA", "DOH", 16000, 28000, 4.5),
    ("Chennai", "Singapore", "MAA", "SIN", 14000, 26000, 4.0),
    ("Hyderabad", "Bangkok", "HYD", "BKK", 15000, 27000, 4.2),
    ("Hyderabad", "Dubai", "HYD", "DXB", 14000, 26000, 4.0),
    ("Pune", "Abu Dhabi", "PNQ", "AUH", 17000, 30000, 4.4),
]

REFUND_TYPES = ["Refundable", "Partial Refund", "Non Refundable"]
DELAY_RISKS = ["Low", "Medium", "High"]


def random_time():
    hour = random.randint(0, 23)
    minute = random.choice([0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55])
    return f"{hour:02d}:{minute:02d}"


def add_hours(time_str, hours):
    base = datetime.strptime(time_str, "%H:%M")
    arrival = base + timedelta(hours=hours)
    return arrival.strftime("%H:%M")


def weekend_multiplier(date_obj):
    if date_obj.weekday() in [4, 5, 6]:
        return random.uniform(1.08, 1.22)
    return random.uniform(0.92, 1.08)


def seasonality_multiplier(date_obj):
    if date_obj.month in [6, 7, 12]:
        return random.uniform(1.12, 1.35)
    return random.uniform(0.9, 1.12)


def demand_level(base_fare):
    if base_fare > 60000:
        return random.choice(["Medium", "High"])
    return random.choice(["Low", "Medium", "High"])


def generate_flights(num_days=45, flights_per_route_per_day=5, output_path=DATA_PATH):
    os.makedirs("data", exist_ok=True)

    rows = []
    today = datetime.today()
    flight_counter = 1001

    for day_offset in range(num_days):
        date_obj = today + timedelta(days=day_offset + 1)
        date_str = date_obj.strftime("%Y-%m-%d")

        for route in ROUTES:
            source, destination, source_code, destination_code, min_fare, max_fare, base_duration = route

            for _ in range(flights_per_route_per_day):
                airline = random.choice(AIRLINES)

                base_fare = random.randint(min_fare, max_fare)
                base_fare = int(base_fare * weekend_multiplier(date_obj) * seasonality_multiplier(date_obj))

                stop_count = random.choices([0, 1, 2], weights=[45, 45, 10])[0]
                layover_hours = 0 if stop_count == 0 else round(random.uniform(1.0, 7.5), 1)
                duration_hours = round(
                    base_duration + layover_hours + (stop_count * random.uniform(0.5, 1.2)),
                    1
                )

                departure_time = random_time()
                arrival_time = add_hours(departure_time, duration_hours)

                baggage_fee = random.choice([0, 0, 1200, 1800, 2500, 3500, 4200])
                seat_fee = random.choice([0, 300, 500, 700, 1000, 1500])
                cancellation_fee = random.choice([1500, 2000, 2500, 3000, 4500, 5500])

                refund_type = random.choices(REFUND_TYPES, weights=[30, 50, 20])[0]

                if stop_count == 0 and airline in ["Emirates", "Qatar Airways", "Singapore Airlines", "Air India"]:
                    delay_risk = random.choices(DELAY_RISKS, weights=[70, 25, 5])[0]
                elif layover_hours > 5:
                    delay_risk = random.choices(DELAY_RISKS, weights=[15, 45, 40])[0]
                else:
                    delay_risk = random.choices(DELAY_RISKS, weights=[35, 45, 20])[0]

                rows.append({
                    "flight_id": f"TF{flight_counter}",
                    "airline": airline,
                    "source": source,
                    "destination": destination,
                    "source_code": source_code,
                    "destination_code": destination_code,
                    "date": date_str,
                    "departure_time": departure_time,
                    "arrival_time": arrival_time,
                    "base_fare": base_fare,
                    "baggage_fee": baggage_fee,
                    "seat_fee": seat_fee,
                    "cancellation_fee": cancellation_fee,
                    "layover_hours": layover_hours,
                    "duration_hours": duration_hours,
                    "stop_count": stop_count,
                    "refund_type": refund_type,
                    "delay_risk": delay_risk,
                    "demand_level": demand_level(base_fare),
                    "day_of_week": date_obj.strftime("%A")
                })

                flight_counter += 1

    df = pd.DataFrame(rows)
    df.to_csv(output_path, index=False)
    return df


def ensure_dataset():
    if not os.path.exists(DATA_PATH):
        return generate_flights()

    df = pd.read_csv(DATA_PATH)

    if df.empty:
        return generate_flights()

    return df


def flight_search_mcp(source, destination, travel_date=None):
    df = ensure_dataset()

    filtered = df[
        (df["source"].str.lower() == source.lower()) &
        (df["destination"].str.lower() == destination.lower())
    ].copy()

    if travel_date and str(travel_date).strip():
        filtered = filtered[filtered["date"] == str(travel_date).strip()].copy()

    return filtered


def hidden_cost_mcp(row, baggage_required=True):
    baggage_cost = row["baggage_fee"] if baggage_required else 0
    hidden_cost = baggage_cost + row["seat_fee"]
    true_total_cost = row["base_fare"] + hidden_cost
    return int(hidden_cost), int(true_total_cost)


def risk_score_mcp(row):
    delay_penalty = {"Low": 300, "Medium": 1200, "High": 2500}.get(row["delay_risk"], 1000)

    refund_penalty = {
        "Refundable": 200,
        "Partial Refund": 900,
        "Non Refundable": 2000
    }.get(row["refund_type"], 1000)

    if row["layover_hours"] >= 5:
        layover_penalty = 2500
    elif row["layover_hours"] >= 3:
        layover_penalty = 1500
    elif row["layover_hours"] > 0:
        layover_penalty = 700
    else:
        layover_penalty = 0

    demand_penalty = {
        "Low": 300,
        "Medium": 800,
        "High": 1500
    }.get(row.get("demand_level", "Medium"), 800)

    total_risk_penalty = delay_penalty + refund_penalty + layover_penalty + demand_penalty

    if total_risk_penalty >= 6000:
        risk_label = "High"
    elif total_risk_penalty >= 3000:
        risk_label = "Medium"
    else:
        risk_label = "Low"

    return int(total_risk_penalty), risk_label


def price_trend_mcp(base_fare, avg_fare):
    if base_fare < avg_fare * 0.85:
        return "Book Now", "This fare is meaningfully below the route average. From a value perspective, this is a strong booking window."
    elif base_fare < avg_fare * 0.95:
        return "Good Deal", "This fare is slightly below the route average. If the travel date is fixed, this is a sensible option."
    return "Explore More Dates", "This fare is close to or above the route average. A flexible date search may reveal a better value option."


def truefare_recommendation_agent(result_df, max_layover, preference):
    filtered = result_df[result_df["layover_hours"] <= max_layover].copy()

    if filtered.empty:
        filtered = result_df.copy()

    if preference == "Cheapest True Cost":
        best = filtered.sort_values("true_total_cost").iloc[0]
    elif preference == "Fastest":
        best = filtered.sort_values("duration_hours").iloc[0]
    elif preference == "Lowest Risk":
        best = filtered.sort_values("risk_penalty").iloc[0]
    else:
        best = filtered.sort_values("truefare_score").iloc[0]

    cheapest_visible = result_df.sort_values("base_fare").iloc[0]

    return best, cheapest_visible


def amd_metrics_mcp(latency, executive_text):
    gpu_available = False
    gpu_name = "Not Available"

    try:
        gpu_available = torch.cuda.is_available()
        if gpu_available:
            gpu_name = torch.cuda.get_device_name(0)
    except Exception:
        gpu_available = False

    if not gpu_available:
        try:
            result = subprocess.run(
                ["rocm-smi", "--showproductname"],
                capture_output=True,
                text=True,
                timeout=5
            )
            output = result.stdout + result.stderr

            if "AMD" in output or "Instinct" in output or "MI" in output or "Card series" in output:
                gpu_available = True
                gpu_name = "AMD GPU detected via ROCm"

                for line in output.splitlines():
                    clean = line.strip()
                    if "Card series" in clean or "Product Name" in clean or "Instinct" in clean or "MI" in clean:
                        gpu_name = clean
                        break
        except Exception:
            pass

    return {
        "gpu_available": gpu_available,
        "gpu_name": gpu_name,
        "pytorch_version": torch.__version__,
        "latency": latency,
        "input_tokens": 75,
        "output_tokens": len(executive_text.split()),
        "cpu_usage": psutil.cpu_percent(),
        "memory_usage": round(psutil.virtual_memory().percent, 2)
    }


def build_summary_cards(best, decision, reason, saving, metrics):
    return f"""
<div class="premium-grid">
    <div class="premium-card highlight">
        <div class="label">Recommended Flight</div>
        <div class="big">{best['airline']}</div>
        <div class="sub">{best['flight_id']} • {best['source']} → {best['destination']}</div>
    </div>

    <div class="premium-card">
        <div class="label">Booking Decision</div>
        <div class="big accent">{decision}</div>
        <div class="sub">{reason}</div>
    </div>

    <div class="premium-card">
        <div class="label">TrueFare Score</div>
        <div class="big">₹{int(best['truefare_score'])}</div>
        <div class="sub">Visible fare: ₹{int(best['base_fare'])}</div>
    </div>

    <div class="premium-card">
        <div class="label">Estimated Saving</div>
        <div class="big success">₹{saving}</div>
        <div class="sub">Compared with the lowest visible fare after risk adjustment</div>
    </div>
</div>

<div class="premium-grid second-row">
    <div class="mini-card"><span>Hidden Cost</span><b>₹{int(best['hidden_cost'])}</b></div>
    <div class="mini-card"><span>Risk Level</span><b>{best['risk_label']}</b></div>
    <div class="mini-card"><span>Layover</span><b>{best['layover_hours']} hrs</b></div>
    <div class="mini-card"><span>Duration</span><b>{best['duration_hours']} hrs</b></div>
    <div class="mini-card"><span>AMD GPU</span><b>{metrics['gpu_name']}</b></div>
</div>
"""


def build_executive_recommendation(best, cheapest_visible, decision, reason, saving, metrics, result_df):
    return f"""
<div class="exec-card">
    <div class="exec-topline">Executive Recommendation</div>
    <h2>✈️ TrueFare AI Recommendation</h2>

    <p class="exec-lead">
        TrueFare AI recommends <strong>{best['airline']} ({best['flight_id']})</strong> for the
        <strong>{best['source']} → {best['destination']}</strong> route on
        <strong>{best['date']}</strong>. This recommendation is not based only on the visible ticket price.
        The system evaluates the full travel value by combining fare, hidden charges, baggage cost,
        refund flexibility, layover exposure, delay risk and demand pressure.
    </p>

    <div class="exec-insight-grid">
        <div class="exec-insight"><span>Visible Fare</span><b>₹{int(best['base_fare'])}</b></div>
        <div class="exec-insight"><span>True Total Cost</span><b>₹{int(best['true_total_cost'])}</b></div>
        <div class="exec-insight"><span>Risk Penalty</span><b>₹{int(best['risk_penalty'])}</b></div>
        <div class="exec-insight"><span>TrueFare Score</span><b>₹{int(best['truefare_score'])}</b></div>
    </div>

    <div class="exec-section">
        <h3>Why this option wins</h3>
        <p>
            The lowest visible fare is <strong>{cheapest_visible['airline']} ({cheapest_visible['flight_id']})</strong>
            at <strong>₹{int(cheapest_visible['base_fare'])}</strong>. However, the lowest sticker price can become
            expensive once baggage, seat fees, cancellation exposure, layover risk and delay probability are added.
            After this full-value analysis, <strong>{best['airline']}</strong> provides the strongest
            risk-adjusted travel value for the selected preference.
        </p>
    </div>

    <div class="exec-section">
        <h3>Booking guidance</h3>
        <p><strong>{decision}:</strong> {reason}</p>
        <p>Estimated value saving compared with the visible-cheapest risk-adjusted option: <strong>₹{saving}</strong>.</p>
    </div>

    <div class="exec-section">
        <h3>Flight quality signals</h3>
        <div class="signal-grid">
            <div><span>Refund Type</span><b>{best['refund_type']}</b></div>
            <div><span>Delay Risk</span><b>{best['delay_risk']}</b></div>
            <div><span>Demand Level</span><b>{best.get('demand_level', 'N/A')}</b></div>
            <div><span>Layover</span><b>{best['layover_hours']} hrs</b></div>
            <div><span>Duration</span><b>{best['duration_hours']} hrs</b></div>
            <div><span>Stops</span><b>{int(best['stop_count'])}</b></div>
        </div>
    </div>

    <div class="exec-section">
        <h3>MCP agent workflow</h3>
        <div class="workflow-row">
            <span>Travel Intent Agent</span>
            <span>Flight Search MCP</span>
            <span>Hidden Cost MCP</span>
            <span>Risk Scoring MCP</span>
            <span>Price Trend MCP</span>
            <span>Decision Agent</span>
        </div>
    </div>

    <div class="exec-section">
        <h3>AMD / model insight metrics</h3>
        <div class="metrics-grid">
            <div><span>AMD GPU Available</span><b>{metrics['gpu_available']}</b></div>
            <div><span>GPU Name</span><b>{metrics['gpu_name']}</b></div>
            <div><span>PyTorch Version</span><b>{metrics['pytorch_version']}</b></div>
            <div><span>Latency</span><b>{metrics['latency']} sec</b></div>
            <div><span>Input Tokens Approx</span><b>{metrics['input_tokens']}</b></div>
            <div><span>Output Tokens Approx</span><b>{metrics['output_tokens']}</b></div>
            <div><span>CPU Usage</span><b>{metrics['cpu_usage']}%</b></div>
            <div><span>Memory Usage</span><b>{metrics['memory_usage']}%</b></div>
            <div><span>Dataset Size</span><b>{len(ensure_dataset())}</b></div>
            <div><span>Flights Analysed</span><b>{len(result_df)}</b></div>
        </div>
    </div>
</div>
"""


def recommend_flight(source, destination, travel_date, baggage_required, max_layover, preference):
    start = time.time()

    df = flight_search_mcp(source, destination, travel_date)

    if df.empty:
        gr.Warning("No generated flight records found for this route/date. Please choose another route or date.")
        return "", "", pd.DataFrame(), None, None

    rows = []
    avg_fare = df["base_fare"].mean()

    for _, row in df.iterrows():
        hidden_cost, true_total = hidden_cost_mcp(row, baggage_required)
        risk_penalty, risk_label = risk_score_mcp(row)
        truefare_score = true_total + risk_penalty

        rows.append({
            **row.to_dict(),
            "hidden_cost": int(hidden_cost),
            "true_total_cost": int(true_total),
            "risk_penalty": int(risk_penalty),
            "risk_label": risk_label,
            "truefare_score": int(truefare_score)
        })

    result_df = pd.DataFrame(rows)

    best, cheapest_visible = truefare_recommendation_agent(result_df, max_layover, preference)
    decision, reason = price_trend_mcp(best["base_fare"], avg_fare)
    saving = max(int(cheapest_visible["truefare_score"] - best["truefare_score"]), 0)

    latency = round(time.time() - start, 4)
    temp_text = f"{best['airline']} {best['source']} {best['destination']} {decision} {reason}"
    metrics = amd_metrics_mcp(latency, temp_text)

    summary_html = build_summary_cards(best, decision, reason, saving, metrics)
    executive_html = build_executive_recommendation(
        best, cheapest_visible, decision, reason, saving, metrics, result_df
    )

    display_df = result_df[[
        "flight_id", "airline", "date", "departure_time",
        "base_fare", "hidden_cost", "true_total_cost",
        "risk_penalty", "truefare_score", "risk_label",
        "refund_type", "layover_hours", "duration_hours"
    ]].sort_values("truefare_score").head(10)

    chart_df = result_df.sort_values("truefare_score").head(10)

    fig = px.bar(
        chart_df,
        x="flight_id",
        y=["base_fare", "true_total_cost", "truefare_score"],
        barmode="group",
        title="Top 10 Flights: Visible Fare vs True Cost vs TrueFare Score"
    )

    risk_df = result_df.sort_values("truefare_score").head(30)

    risk_fig = px.scatter(
        risk_df,
        x="base_fare",
        y="truefare_score",
        size="layover_hours",
        color="risk_label",
        hover_name="airline",
        title="Fare Risk Map: Cheap vs True Value"
    )

    return summary_html, executive_html, display_df, fig, risk_fig


df_initial = ensure_dataset()
source_choices = sorted(df_initial["source"].unique().tolist())
destination_choices = sorted(df_initial["destination"].unique().tolist())
date_choices = sorted(df_initial["date"].unique().tolist())

default_source = "Kolkata" if "Kolkata" in source_choices else source_choices[0]
default_destination = "Dubai" if "Dubai" in destination_choices else destination_choices[0]

default_route_dates = df_initial[
    (df_initial["source"] == default_source) &
    (df_initial["destination"] == default_destination)
]["date"].unique().tolist()

default_date = sorted(default_route_dates)[0] if default_route_dates else date_choices[0]


custom_css = """
footer {display: none !important;}

.gradio-container {
    max-width: 1400px !important;
    font-family: Inter, Arial, sans-serif !important;
}

body {
    background:
        radial-gradient(circle at top left, rgba(56, 189, 248, 0.22), transparent 30%),
        radial-gradient(circle at top right, rgba(124, 92, 255, 0.20), transparent 28%),
        linear-gradient(135deg, #050814, #0b1020 45%, #10192f) !important;
    color: #111827 !important;
}

.gradio-container,
.gradio-container *,
.markdown,
.markdown *,
.prose,
.prose *,
label,
span,
p,
h1,
h2,
h3,
h4,
h5,
h6 {
    color: #111827 !important;
}

#truefare-hero {
    padding: 34px;
    border-radius: 28px;
    background: linear-gradient(135deg, rgba(255,255,255,0.96), rgba(235,242,255,0.92));
    border: 1px solid rgba(255,255,255,0.45);
    box-shadow: 0 25px 70px rgba(0,0,0,0.22);
    margin-bottom: 20px;
}

#truefare-hero h1 {
    font-size: 54px;
    line-height: 1;
    margin-bottom: 8px;
    letter-spacing: -1.5px;
    color: #07111f !important;
}

#truefare-hero p {
    font-size: 17px;
    color: #374151 !important;
    line-height: 1.55;
}

.badge {
    display: inline-block;
    padding: 8px 13px;
    border-radius: 999px;
    background: rgba(24, 214, 255, 0.13);
    border: 1px solid rgba(24, 214, 255, 0.28);
    color: #0369a1 !important;
    font-weight: 800;
    font-size: 13px;
    margin-bottom: 14px;
}

.premium-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 16px;
    margin: 18px 0;
}

.premium-card {
    padding: 22px;
    border-radius: 22px;
    background: linear-gradient(135deg, rgba(255,255,255,0.98), rgba(239,246,255,0.94));
    border: 1px solid rgba(148,163,184,0.28);
    box-shadow: 0 18px 45px rgba(0,0,0,0.12);
    min-height: 145px;
}

.premium-card.highlight {
    background: linear-gradient(135deg, rgba(219,244,255,1), rgba(235,232,255,1));
    border: 1px solid rgba(14,165,233,0.35);
}

.label {
    color: #475569 !important;
    font-size: 13px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: .7px;
}

.big {
    font-size: 28px;
    font-weight: 900;
    color: #0f172a !important;
    margin-top: 8px;
    line-height: 1.1;
}

.sub {
    color: #475569 !important;
    font-size: 13px;
    margin-top: 10px;
    line-height: 1.4;
}

.accent { color: #0369a1 !important; }
.success { color: #047857 !important; }

.second-row {
    grid-template-columns: repeat(5, minmax(0, 1fr));
}

.mini-card {
    padding: 16px 18px;
    border-radius: 18px;
    background: rgba(255,255,255,0.95);
    border: 1px solid rgba(148,163,184,0.26);
    display: flex;
    justify-content: space-between;
    gap: 12px;
    align-items: center;
    box-shadow: 0 12px 30px rgba(0,0,0,0.08);
}

.mini-card span {
    color: #475569 !important;
    font-size: 13px;
}

.mini-card b {
    color: #111827 !important;
    font-size: 16px;
    text-align: right;
}

.exec-card {
    padding: 30px;
    border-radius: 28px;
    background: linear-gradient(135deg, rgba(255,255,255,0.98), rgba(241,245,249,0.96));
    border: 1px solid rgba(148,163,184,0.30);
    box-shadow: 0 24px 70px rgba(0,0,0,0.16);
    margin-top: 12px;
}

.exec-topline {
    display: inline-block;
    padding: 8px 14px;
    border-radius: 999px;
    background: rgba(14,165,233,0.10);
    color: #0369a1 !important;
    font-size: 13px;
    font-weight: 900;
    letter-spacing: .5px;
    text-transform: uppercase;
    margin-bottom: 12px;
}

.exec-card h2 {
    color: #0f172a !important;
    font-size: 36px;
    margin: 6px 0 14px;
    letter-spacing: -0.8px;
}

.exec-lead {
    font-size: 17px;
    line-height: 1.75;
    color: #334155 !important;
    max-width: 1100px;
}

.exec-lead strong,
.exec-section strong {
    color: #0f172a !important;
    font-weight: 900;
}

.exec-insight-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 14px;
    margin: 22px 0;
}

.exec-insight {
    padding: 18px;
    border-radius: 18px;
    background: #f8fafc;
    border: 1px solid rgba(148,163,184,0.28);
}

.exec-insight span {
    display: block;
    font-size: 13px;
    color: #64748b !important;
    font-weight: 800;
    text-transform: uppercase;
}

.exec-insight b {
    display: block;
    font-size: 25px;
    color: #0f172a !important;
    margin-top: 7px;
}

.exec-section {
    padding-top: 18px;
    margin-top: 18px;
    border-top: 1px solid rgba(148,163,184,0.24);
}

.exec-section h3 {
    color: #0f172a !important;
    font-size: 22px;
    margin-bottom: 8px;
}

.exec-section p {
    color: #334155 !important;
    line-height: 1.7;
    font-size: 16px;
}

.signal-grid,
.metrics-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 12px;
    margin-top: 12px;
}

.signal-grid div,
.metrics-grid div {
    padding: 14px 16px;
    border-radius: 16px;
    background: #ffffff;
    border: 1px solid rgba(148,163,184,0.25);
}

.signal-grid span,
.metrics-grid span {
    display: block;
    color: #64748b !important;
    font-size: 12px;
    font-weight: 800;
    text-transform: uppercase;
}

.signal-grid b,
.metrics-grid b {
    display: block;
    color: #111827 !important;
    margin-top: 5px;
    font-size: 15px;
}

.workflow-row {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
}

.workflow-row span {
    padding: 10px 13px;
    border-radius: 999px;
    background: linear-gradient(135deg, rgba(14,165,233,0.12), rgba(124,92,255,0.10));
    border: 1px solid rgba(14,165,233,0.18);
    color: #0f172a !important;
    font-weight: 800;
    font-size: 13px;
}

.button-row {
    display: flex !important;
    justify-content: flex-end !important;
    align-items: center !important;
}

.small-btn {
    max-width: 190px !important;
    min-width: 170px !important;
    height: 42px !important;
    margin-left: auto !important;
}

button {
    border-radius: 14px !important;
    font-weight: 800 !important;
    background: linear-gradient(135deg, #18d6ff, #7c5cff) !important;
    border: none !important;
    box-shadow: 0 14px 35px rgba(80,120,255,0.30) !important;
    color: #ffffff !important;
}

button * {
    color: #ffffff !important;
}

textarea, input, select {
    border-radius: 14px !important;
    color: #111827 !important;
}

#flight_table,
#flight_table *,
#flight_table table,
#flight_table thead,
#flight_table tbody,
#flight_table tr,
#flight_table td,
#flight_table th,
#flight_table div,
#flight_table span {
    color: #111827 !important;
}

#flight_table .ag-root-wrapper,
#flight_table .ag-root,
#flight_table .ag-header,
#flight_table .ag-header-cell,
#flight_table .ag-header-cell-text,
#flight_table .ag-row,
#flight_table .ag-cell,
#flight_table .ag-center-cols-container,
#flight_table .ag-center-cols-viewport {
    color: #111827 !important;
    background-color: #ffffff !important;
}

#flight_table .ag-header,
#flight_table th {
    background-color: #f1f5f9 !important;
    color: #0f172a !important;
    font-weight: 800 !important;
}

#flight_table .ag-cell,
#flight_table td {
    color: #111827 !important;
    font-weight: 600 !important;
    background-color: #ffffff !important;
}

#flight_table {
    border-radius: 18px !important;
    overflow: hidden !important;
    border: 1px solid rgba(148, 163, 184, 0.35) !important;
    background: #ffffff !important;
}

@media(max-width: 1000px) {
    .premium-grid,
    .second-row,
    .exec-insight-grid,
    .signal-grid,
    .metrics-grid {
        grid-template-columns: 1fr 1fr;
    }

    #truefare-hero h1 {
        font-size: 40px;
    }

    .exec-card h2 {
        font-size: 30px;
    }
}

@media(max-width: 650px) {
    .premium-grid,
    .second-row,
    .exec-insight-grid,
    .signal-grid,
    .metrics-grid {
        grid-template-columns: 1fr;
    }
}
"""


with gr.Blocks(title="TrueFare AI", theme=gr.themes.Soft(), css=custom_css) as demo:
    gr.HTML("""
    <div id="truefare-hero">
        <div class="badge">TCS & AMD AI Hackathon • Track 1 Agents • MCP-Powered Prototype</div>
        <h1>✈️ TrueFare AI</h1>
        <p>
            Synthetic Flight Market Simulator + MCP-Powered Fare Optimizer.
            TrueFare AI finds the real cheapest flight by analysing hidden costs,
            baggage fees, layover risk, refund risk, delay risk, demand pressure and booking urgency.
        </p>
    </div>
    """)

    gr.Markdown("## Search Preferences")

    with gr.Row():
        source = gr.Dropdown(label="From", choices=source_choices, value=default_source, scale=1)
        destination = gr.Dropdown(label="To", choices=destination_choices, value=default_destination, scale=1)
        travel_date = gr.Dropdown(label="Travel Date", choices=date_choices, value=default_date, scale=1)

    with gr.Row():
        baggage = gr.Checkbox(label="Baggage Required", value=True, scale=1)
        max_layover = gr.Slider(label="Max Layover Hours", minimum=0, maximum=12, value=6, step=0.5, scale=2)
        preference = gr.Dropdown(
            label="Preference",
            choices=["Best Value", "Cheapest True Cost", "Fastest", "Lowest Risk"],
            value="Best Value",
            scale=1
        )

    with gr.Row(elem_classes="button-row"):
        btn = gr.Button("Find Best Flight", variant="primary", elem_classes="small-btn")

    gr.Markdown("## AI Recommendation Summary")
    summary = gr.HTML()

    gr.Markdown("## Executive Recommendation")
    executive = gr.HTML()

    gr.Markdown("## TrueFare Comparison Table")
    table = gr.Dataframe(
        label="Flight Comparison",
        wrap=True,
        elem_id="flight_table"
    )

    with gr.Row():
        with gr.Column():
            gr.Markdown("## Fare Comparison")
            chart = gr.Plot(label="Fare Comparison Chart")

        with gr.Column():
            gr.Markdown("## Fare Risk Map")
            risk_chart = gr.Plot(label="Fare Risk Map")

    btn.click(
        recommend_flight,
        inputs=[source, destination, travel_date, baggage, max_layover, preference],
        outputs=[
            summary,
            executive,
            table,
            chart,
            risk_chart
        ],
        show_progress=True
    )


if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=True,
        show_error=True
    )