from fastapi import FastAPI
from forecast import get_forecast

app = FastAPI(title="Clinic Stock Assistant")
report = get_forecast()  # calculated once, when the server starts


@app.get("/forecasts")
def all_forecasts():
    return report


@app.get("/alerts")
def alerts():
    return [item for item in report["forecasts"] if item["needs_review"]]