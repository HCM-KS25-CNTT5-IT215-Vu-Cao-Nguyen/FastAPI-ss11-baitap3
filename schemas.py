from pydantic import BaseModel, Field
from typing import Literal


class DeviceCreate(BaseModel):
    device_code: str
    device_name: str = Field(min_length=3)
    department: str
    status: Literal["ACTIVE", "INACTIVE"] = "ACTIVE"


class DeviceResponse(BaseModel):
    id: int
    device_code: str
    device_name: str
    department: str
    status: str

    class Config:
        from_attributes = True