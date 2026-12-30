import csv
import sqlite3

db = sqlite3.connect("clinic.db")
db.execute("DROP TABLE IF EXISTS stock")  # start fresh on each run
db.execute("""
    CREATE TABLE stock (
        date TEXT NOT NULL,
        clinic TEXT NOT NULL,
        medicine TEXT NOT NULL,
        used INTEGER NOT NULL CHECK (used >= 0),
        stock INTEGER NOT NULL CHECK (stock >= 0),
        UNIQUE (date, clinic, medicine)
    )
""")

seen = set()
saved = 0
rejected = []

with open("stock_data.csv", newline="") as file:
    for row in csv.DictReader(file):
        key = (row["date"], row["clinic"], row["medicine"])
        if key in seen:
            rejected.append({**row, "reason": "duplicate"})
            continue
        seen.add(key)
        if row["used"] == "":
            rejected.append({**row, "reason": "missing value"})
        elif int(row["used"]) < 0:
            rejected.append({**row, "reason": "negative value"})
        else:
            db.execute(
                "INSERT INTO stock VALUES (?, ?, ?, ?, ?)",
                (*key, int(row["used"]), int(row["stock"])),
            )
            saved += 1

db.commit()
db.close()

with open("rejected_rows.csv", "w", newline="") as file:
    fields = ["date", "clinic", "medicine", "used", "stock", "reason"]
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rejected)

print("Saved:", saved)
print("Rejected:", len(rejected))