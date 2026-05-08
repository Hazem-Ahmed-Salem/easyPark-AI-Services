from pydantic import BaseModel, Field, computed_field
from typing import Annotated


categorical_features = ["ParkingLocation", "TrafficConditionNearby"]

park_capacity = {
    "Al‑Azhar Park": 1200,
    "Bibliotheca Alexandrina": 690,
    "Borg El Arab Stadium": 3103,
    "Cairo International Stadium": 3883,
    "Tanta University Faculty of Engineering Parking": 387,
    "Omar Parking": 577,
    "Citystars Mall": 2803,
    "Cleopatra Mall": 1920,
    "Al-Sultan Parking": 485,
    "Grand Egyptian Museum": 687,
    "Emaar Delta": 470,
    "Mall of Arabia": 2937,
    "Mall of Egypt": 2009,
    "Mall of Tanta": 1322
}

days_dict = {
    "Monday": 0,
    "Tuesday": 1,
    "Wednesday": 2,
    "Thursday": 3,
    "Friday": 4,
    "Saturday": 5,
    "Sunday": 6
}


class GarageAvailRequest(BaseModel):
    ParkingLocation: Annotated[str, Field(..., description="What Parking user want")]
    TrafficConditionNearby: Annotated[str, Field(default="low", description="How is the traffic")]
    QueueLength: Annotated[int, Field(default=6, description="How many cars are in the queue")]
    IsSpecialDay: Annotated[int, Field(default=0, description="Is today a holiday")]
    Hour: Annotated[int, Field(..., description="When do you want to park")]
    day: Annotated[str, Field(..., description="in which day you want to park")]


    @computed_field
    @property
    def Capacity(self) -> int:
        return park_capacity[self.ParkingLocation]
    
    @computed_field
    @property
    def DayOfWeek(self) -> int:
        return days_dict[self.day]
    
    @computed_field
    @property
    def IsWeekend(self) -> int:
        return 1 if self.DayOfWeek in [4,5] else 0


class GarageAvailResponse(BaseModel):
    ParkingLocation: Annotated[str, Field(..., description="What Parking user want")]
    availability: float
