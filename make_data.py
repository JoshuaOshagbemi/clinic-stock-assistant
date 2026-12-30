import csv
import random
from datetime import date, timedelta

random.seed(42)  # same "random" data on every run

clinics = ["Demo Clinic A", "Demo Clinic B", "Demo Clinic C"]
medicines = {  # name: average units used per day
    "Paracetamol": 20,
    "Amoxicillin": 12,
    "ORS sachets": 10,
    "Artemether-Lumefantrine": 15,
}

rows = []
for clinic in clinics:
    for medicine, average in medicines.items():
        stock = 600
        wait = None  # days until the next delivery
        for i in range(365):
            day = date(2026, 1, 1) + timedelta(days=i)
            if wait == 0:
                stock += 600
                wait = None
            demand = random.randint(average // 2, average * 3 // 2)
            # assumption: more malaria cases in the rainy season
            if medicine == "Artemether-Lumefantrine" and 6 <= day.month <= 10:
                demand *= 2
            used = min(demand, stock)  # can't use what you don't have
            stock -= used
            if wait is not None:
                wait -= 1
            elif stock < 150:
                wait = random.randint(3, 14)
            rows.append([day.isoformat(), clinic, medicine, used, stock])

# add mistakes on purpose, for our cleaning step to catch
for row in random.sample(rows, 20):
    row[3] = ""  # missing value
for row in random.sample(rows, 10):
    row[3] = -5  # impossible value
rows += random.sample(rows, 15)  # duplicates

with open("stock_data.csv", "w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["date", "clinic", "medicine", "used", "stock"])
    writer.writerows(rows)

print("Created", len(rows), "rows")