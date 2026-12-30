import sqlite3
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

db = sqlite3.connect("clinic.db")
rows = db.execute(
    "SELECT date, clinic, medicine, used, stock FROM stock ORDER BY date"
).fetchall()
db.close()

medicines = sorted({row[2] for row in rows})
history = {}  # past daily use for each clinic and medicine
latest = {}   # newest stock level
examples = []

for date, clinic, medicine, used, stock in rows:
    key = (clinic, medicine)
    past = history.setdefault(key, [])
    latest[key] = (date, stock)
    if stock == 0:
        continue  # an empty shelf hides the real demand
    if len(past) >= 28:
        average = sum(past[-28:]) / 28
        features = [average, int(date[5:7]), medicines.index(medicine)]
        examples.append((date, features, used))
    past.append(used)

# train on the past, test on later months the model has never seen
train = [e for e in examples if e[0] < "2026-10-01"]
test = [e for e in examples if e[0] >= "2026-10-01"]

model = RandomForestRegressor(n_estimators=200, min_samples_leaf=20, random_state=42)
model.fit([e[1] for e in train], [e[2] for e in train])

actual = [e[2] for e in test]
baseline_error = mean_absolute_error(actual, [e[1][0] for e in test])
model_error = mean_absolute_error(actual, model.predict([e[1] for e in test]))
print(f"Simple average error: {baseline_error:.2f} units per day")
print(f"Model error:          {model_error:.2f} units per day")

use_model = model_error < baseline_error
print("Using:", "model" if use_model else "simple average")
print()

for (clinic, medicine), (date, stock) in sorted(latest.items()):
    average = sum(history[(clinic, medicine)][-28:]) / 28
    features = [average, int(date[5:7]), medicines.index(medicine)]
    daily = model.predict([features])[0] if use_model else average
    days_left = stock / daily
    warning = "  <-- REVIEW REORDER" if days_left < 14 else ""
    print(f"{clinic} | {medicine}: {days_left:.0f} days left{warning}")