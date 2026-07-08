from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from datetime import datetime

from database import Base, engine, get_db
from models import MedicalDevice
from schemas import DeviceCreate

Base.metadata.create_all(bind=engine)

app = FastAPI()


def response(status_code, message, error, data, path):
    return {
        "statusCode": status_code,
        "message": message,
        "error": error,
        "data": data,
        "path": path,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }


# ===================== Custom Exception =====================
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "statusCode": exc.status_code,
            "message": exc.detail,
            "error": "Not Found",
            "data": None,
            "path": request.url.path,
            "timestamp": datetime.utcnow().isoformat() + "Z"
        },
    )


# ===================== POST /devices =====================
@app.post("/devices", status_code=201)
def create_device(
    device: DeviceCreate,
    request: Request,
    db: Session = Depends(get_db),
):
    new_device = MedicalDevice(
        device_code=device.device_code,
        device_name=device.device_name,
        department=device.department,
        status=device.status,
    )

    try:
        db.add(new_device)
        db.commit()
        db.refresh(new_device)

        return response(
            201,
            "Thêm thiết bị y tế thành công",
            None,
            {
                "id": new_device.id,
                "device_code": new_device.device_code,
                "device_name": new_device.device_name,
                "department": new_device.department,
                "status": new_device.status.value,
            },
            request.url.path,
        )

    except IntegrityError:
        db.rollback()
        return response(
            400,
            "Device code already exists",
            "Bad Request",
            None,
            request.url.path,
        )

    except Exception:
        db.rollback()
        return response(
            500,
            "Internal Server Error",
            "Server Error",
            None,
            request.url.path,
        )


# ===================== GET /devices =====================
@app.get("/devices")
def get_devices(
    request: Request,
    db: Session = Depends(get_db),
):
    devices = db.query(MedicalDevice).all()

    data = []

    for device in devices:
        data.append(
            {
                "id": device.id,
                "device_code": device.device_code,
                "device_name": device.device_name,
                "department": device.department,
                "status": device.status.value,
            }
        )

    return response(
        200,
        "Lấy danh sách thiết bị thành công",
        None,
        data,
        request.url.path,
    )


# ===================== GET /devices/{device_id} =====================
@app.get("/devices/{device_id}")
def get_device(
    device_id: int,
    request: Request,
    db: Session = Depends(get_db),
):
    device = (
        db.query(MedicalDevice)
        .filter(MedicalDevice.id == device_id)
        .first()
    )

    if not device:
        raise HTTPException(
            status_code=404,
            detail="Device not found",
        )

    return response(
        200,
        "Lấy thông tin thiết bị thành công",
        None,
        {
            "id": device.id,
            "device_code": device.device_code,
            "device_name": device.device_name,
            "department": device.department,
            "status": device.status.value,
        },
        request.url.path,
    )