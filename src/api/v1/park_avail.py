# from fastapi import APIRouter
# from fastapi.responses import JSONResponse
# from domain.park_avail.schema import ParkingRequest, categorical_features
# import joblib
# import pandas as pd


# model = joblib.load("parking_availability.joblib")
# encoder = joblib.load("encoder.joblib")


# router = APIRouter(prefix="/ai/v1/park_avail", tags=["Parking_Availability"])

# @router.post("/predict")
# def predict_occupancy(data: ParkingRequest):
#     input_df = pd.DataFrame([{
#         "ParkingLocation": data.ParkingLocation,
#         "Capacity": data.Capacity,
#         "TrafficConditionNearby": data.TrafficConditionNearby,
#         "QueueLength": data.QueueLength,
#         "IsSpecialDay": data.IsSpecialDay,
#         "Hour": data.Hour,
#         "DayOfWeek": data.DayOfWeek,
#         "IsWeekend": data.IsWeekend
#     }])

#     input_df[categorical_features] = encoder.transform(input_df[categorical_features])
#     prediction = model.predict(input_df)[0]

#     return JSONResponse(status_code=200, content={"occupancy level":round(float(prediction),2)})