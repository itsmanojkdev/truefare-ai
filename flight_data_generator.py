import random
import pandas as pd
from datetime import datetime, timedelta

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

def generate_flights(num_days=30, flights_per_route_per_day=3, output_path="data/generated_flights.csv"):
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
                duration_hours = round(base_duration + layover_hours + (stop_count * random.uniform(0.5, 1.2)), 1)

                departure_time = random_time()
                arrival_time = add_hours(departure_time, duration_hours)

                baggage_fee = random.choice([0, 0, 1200, 1800, 2500, 3500, 4200])
                seat_fee = random.choice([0, 300, 500, 700, 1000, 1500])
                cancellation_fee = random.choice([1500, 2000, 2500, 3000, 4500, 5500])

                refund_type = random.choices(
                    REFUND_TYPES,
                    weights=[30, 50, 20]
                )[0]

                if stop_count == 0 and airline in ["Emirates", "Qatar Airways", "Singapore Airlines", "Air India"]:
                    delay_risk = random.choices(DELAY_RISKS, weights=[70, 25, 5])[0]
                elif layover_hours > 5:
                    delay_risk = random.choices(DELAY_RISKS, weights=[15, 45, 40])[0]
                else:
                    delay_risk = random.choices(DELAY_RISKS, weights=[35, 45, 20])[0]

                demand = demand_level(base_fare)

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
                    "demand_level": demand,
                    "day_of_week": date_obj.strftime("%A")
                })

                flight_counter += 1

    df = pd.DataFrame(rows)
    df.to_csv(output_path, index=False)
    return df

if __name__ == "__main__":
    df = generate_flights(num_days=30, flights_per_route_per_day=4)
    print(f"Generated {len(df)} flight records")
    print(df.head())