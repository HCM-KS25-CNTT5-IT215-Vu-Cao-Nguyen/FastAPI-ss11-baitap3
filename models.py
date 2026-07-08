from sqlalchemy import Column, Integer, String, Enum
from database import Base
import enum


class DeviceStatus(str, enum.Enum):
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"


class MedicalDevice(Base):
    __tablename__ = "medical_devices"

    id = Column(Integer, primary_key=True, index=True)
    device_code = Column(String(50), unique=True, nullable=False)
    device_name = Column(String(255), nullable=False)
    department = Column(String(100), nullable=False)
    status = Column(
        Enum(DeviceStatus),
        default=DeviceStatus.ACTIVE,
        nullable=False
    )