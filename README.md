# TrueFare AI

## Synthetic Flight Market Simulator + MCP-Powered Fare Optimizer

TrueFare AI is an AI-powered flight fare optimization prototype built for the **AMD AI Hackathon 2026**.

The project solves a common travel-booking problem: the cheapest visible flight is not always the cheapest real option. Hidden baggage charges, seat fees, refund policy, layover risk, delay risk and demand pressure can make a low-ticket price more expensive in real life.

TrueFare AI generates a large synthetic flight market dataset and uses MCP-style agents to recommend the best risk-adjusted flight option.

---

## Project Title

**TrueFare AI — Synthetic Flight Market Simulator + MCP-Powered Fare Optimizer**

---

## Key Features

* Synthetic flight market generation
* No external API dependency
* Multiple routes and travel dates
* Hidden cost calculation
* Baggage and seat fee analysis
* Refund risk scoring
* Delay risk scoring
* Layover risk analysis
* Demand pressure penalty
* TrueFare Score calculation
* Best flight recommendation
* Executive recommendation summary
* Flight comparison table
* Fare comparison chart
* Fare risk map
* AMD GPU / ROCm environment detection
* PyTorch version and latency metrics
* Premium Gradio-based web UI

---

## Hackathon Track Mapping

This project fits under:

**Track 1: Agents**

Relevant use cases:

* **AGENTS_011 — Next Generation Customer Experience**
* **AGENTS_036 — Personalization / Product Recommendations**
* **AGENTS_041 — Conversational Commerce**

---

## System Architecture

```text
User Search Preferences
        ↓
Travel Intent Agent
        ↓
Synthetic Flight Market Generator
        ↓
Flight Search MCP Server
        ↓
Hidden Cost MCP Server
        ↓
Risk Scoring MCP Server
        ↓
Price Trend MCP Server
        ↓
TrueFare Decision Agent
        ↓
Executive Recommendation + Charts + AMD Metrics
```

---

## Technology Stack

* Python 3
* Gradio
* Pandas
* Plotly
* PyTorch
* psutil
* AMD ROCm environment
* AMD Instinct GPU detection using PyTorch / rocm-smi

---

## Recommended AMD Notebook Image

Use the following AMD Developer Cloud notebook image:

```text
ROCm 7.2 + Ubuntu 24.04 + Torch 2.10.0
```

This image is recommended because it supports PyTorch with AMD ROCm and can detect AMD Instinct GPUs.

---

## Folder Structure

```text
truefare-ai/
│
├── app.py
├── data/
│   └── generated_flights.csv
│
└── README.md
```

The dataset file is generated automatically if it does not already exist.

---

## Installation Guide

### 1. Open Terminal

Inside the AMD notebook environment, open a terminal.

### 2. Create Project Folder

```bash
cd /workspace/shared
mkdir -p truefare-ai
cd truefare-ai
mkdir -p data
```

### 3. Install Required Packages

```bash
python3 -m pip install --upgrade gradio pandas plotly psutil torch
```

### 4. Add Application Code

Create the main application file:

```bash
nano app.py
```

Paste the full TrueFare AI `app.py` code into this file.

Save the file:

```text
CTRL + O
ENTER
CTRL + X
```

---

## Running the Application

Run the app:

```bash
cd /workspace/shared/truefare-ai
python3 app.py
```

The app will start on port `7860`.

You should see output similar to:

```text
Running on local URL: http://0.0.0.0:7860
```

---

## Opening the App in AMD Notebook

Do not open `0.0.0.0:7860` directly.

First, get your current Jupyter instance ID:

```bash
jupyter server list
```

You will see a URL like:

```text
http://jupyter-hack-team-xxxx:8888/...
```

Copy only the instance ID part, for example:

```text
jupyter-hack-team-1580-260609071934-e89de137
```

Open the app using this format:

```text
https://notebooks.amd.com/YOUR-INSTANCE-ID/proxy/7860/
```

Example:

```text
https://notebooks.amd.com/jupyter-hack-team-1580-260609071934-e89de137/proxy/7860/
```

---

## GPU Verification

Run this command to verify PyTorch and GPU access:

```bash
python3 - << 'EOF'
import torch

print("Torch version:", torch.__version__)
print("GPU available:", torch.cuda.is_available())
print("GPU count:", torch.cuda.device_count())

if torch.cuda.is_available():
    print("GPU name:", torch.cuda.get_device_name(0))
EOF
```

Also verify AMD ROCm GPU status:

```bash
rocm-smi
```

Expected GPU output may include:

```text
AMD Instinct MI300X
```

---

## Dataset Generation

TrueFare AI automatically creates a synthetic dataset at:

```text
data/generated_flights.csv
```

The dataset includes thousands of generated flight records with:

* Flight ID
* Airline
* Source city
* Destination city
* Airport codes
* Travel date
* Departure time
* Arrival time
* Base fare
* Baggage fee
* Seat fee
* Cancellation fee
* Layover hours
* Duration
* Stop count
* Refund type
* Delay risk
* Demand level
* Day of week

Default dataset size:

```text
16 routes × 45 days × 5 flights per route per day = 3600 records
```

---

## Supported Routes

The app currently generates flight data for routes such as:

* Kolkata → Dubai
* Kolkata → Bangkok
* Kolkata → Singapore
* Delhi → Dubai
* Delhi → London
* Delhi → Toronto
* Mumbai → Dubai
* Mumbai → Singapore
* Mumbai → Paris
* Bengaluru → Dubai
* Bengaluru → New York
* Chennai → Doha
* Chennai → Singapore
* Hyderabad → Bangkok
* Hyderabad → Dubai
* Pune → Abu Dhabi

---

## How TrueFare Score Works

TrueFare AI calculates:

```text
True Total Cost = Base Fare + Hidden Cost
```

Where:

```text
Hidden Cost = Baggage Fee + Seat Fee
```

Then it calculates risk penalty using:

* Delay risk
* Refund policy
* Layover duration
* Demand level

Final score:

```text
TrueFare Score = True Total Cost + Risk Penalty
```

The lowest TrueFare Score is considered the best risk-adjusted flight option.

---

## MCP-Style Agent Workflow

TrueFare AI uses an MCP-inspired architecture:

### 1. Travel Intent Agent

Reads the user’s selected route, date, baggage preference, layover limit and travel preference.

### 2. Flight Search MCP Server

Searches the generated flight market dataset.

### 3. Hidden Cost MCP Server

Calculates baggage, seat fee and hidden travel costs.

### 4. Risk Scoring MCP Server

Scores refund risk, delay risk, layover risk and demand risk.

### 5. Price Trend MCP Server

Checks whether the selected fare is below or above route average.

### 6. TrueFare Decision Agent

Selects the best flight based on the selected preference:

* Best Value
* Cheapest True Cost
* Fastest
* Lowest Risk

### 7. Report Generator

Generates executive recommendation, table and charts.

---

## Using the App

1. Select **From** city
2. Select **To** city
3. Select **Travel Date**
4. Choose whether baggage is required
5. Set maximum layover hours
6. Select preference:

   * Best Value
   * Cheapest True Cost
   * Fastest
   * Lowest Risk
7. Click **Find Best Flight**

The app will display:

* AI Recommendation Summary
* Executive Recommendation
* TrueFare Comparison Table
* Fare Comparison Chart
* Fare Risk Map
* AMD / model insight metrics

---

## Demo Recording Guide

Recommended demo length: **2–3 minutes**

Suggested flow:

1. Show the TrueFare AI home screen
2. Explain the problem:

   * Cheapest visible flight is not always the cheapest real option
3. Select route, date and preferences
4. Click **Find Best Flight**
5. Explain the recommendation cards
6. Show the executive recommendation
7. Show AMD GPU detection and PyTorch metrics
8. Show comparison table and charts
9. Conclude with business impact

---

## Demo Script

```text
Hi, this is TrueFare AI, a Synthetic Flight Market Simulator and MCP-Powered Fare Optimizer built for the AMD AI Hackathon.

The problem is that the cheapest visible flight is not always the cheapest real option. Hidden baggage fees, seat charges, layover risk, delay risk, refund policy and demand pressure can make a cheap ticket expensive.

Here I select the route, travel date, baggage requirement, layover limit and preference. When I click Find Best Flight, TrueFare AI analyses the generated flight market and recommends the best risk-adjusted flight.

The system uses MCP-style agents including Flight Search MCP, Hidden Cost MCP, Risk Scoring MCP, Price Trend MCP and Decision Agent.

The result shows the recommended flight, TrueFare score, estimated saving, executive recommendation, comparison table and charts.

The app also captures AMD environment metrics including AMD Instinct GPU detection, PyTorch version, latency, token estimate, CPU usage and memory usage.

This makes the prototype scalable, API-independent and useful for travel platforms, enterprise travel desks and conversational commerce.
```

---

## Troubleshooting

### App is not opening

Check if the app is running:

```bash
curl http://127.0.0.1:7860 | head
```

If HTML output appears, the app is running.

Use the proxy URL:

```text
https://notebooks.amd.com/YOUR-INSTANCE-ID/proxy/7860/
```

---

### Port already in use

Stop old app processes:

```bash
pkill -f app.py
pkill -f gradio
```

Run again:

```bash
python3 app.py
```

---

### GPU shows Not Available

Check ROCm:

```bash
rocm-smi
```

Check PyTorch:

```bash
python3 - << 'EOF'
import torch
print(torch.__version__)
print(torch.cuda.is_available())
print(torch.cuda.device_count())
if torch.cuda.is_available():
    print(torch.cuda.get_device_name(0))
EOF
```

Use the correct AMD notebook image:

```text
ROCm 7.2 + Ubuntu 24.04 + Torch 2.10.0
```

---

### Gradio public link hangs

Use local proxy mode instead of public share.

In `app.py`, keep:

```python
share=False
```

Open using:

```text
https://notebooks.amd.com/YOUR-INSTANCE-ID/proxy/7860/
```

---

## Submission Assets

For hackathon submission, prepare:

* Final PPT
* Demo recording
* App screenshot
* AMD GPU proof screenshot
* README.md
* Source code

---

## Future Enhancements

* Real flight API integration
* Live fare monitoring
* User profile based personalization
* Corporate travel policy integration
* Price prediction model
* Alert system for fare drops
* Conversational booking assistant
* Multi-currency support
* Hotel and cab cost integration
* Carbon emission score

---

## Project Summary

TrueFare AI demonstrates how agentic AI can improve flight booking decisions by looking beyond the visible ticket price. It combines synthetic data simulation, MCP-style tool orchestration, risk scoring, explainable recommendations and AMD environment metrics into a complete hackathon-ready prototype.
