import pandas as pd
from src.domain.park_avail.schema import (
    categorical_features,
    )

async def run_model_availability(model,encoder,data):
    input_df = pd.DataFrame([{
        "ParkingLocation": data.ParkingLocation,
        "Capacity": data.Capacity,
        "TrafficConditionNearby": data.TrafficConditionNearby,
        "QueueLength": data.QueueLength,
        "IsSpecialDay": data.IsSpecialDay,
        "Hour": data.Hour,
        "DayOfWeek": data.DayOfWeek,
        "IsWeekend": data.IsWeekend
    }])

    input_df[categorical_features] = encoder.transform(input_df[categorical_features])
    prediction = model.predict(input_df)[0]
    return prediction