from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum

app = FastAPI()

class StatusEnum(str, Enum):
    AVAILABLE = "AVAILABLE"
    IN_USE = "IN_USE"
    MAINTENANCE = "MAINTENANCE"

class SlotEnum(str, Enum):
    MORNING = "MORNING"
    AFTERNOON = "AFTERNOON"
    EVENING = "EVENING"

rooms = [
    {"id": 1, "code": "R101", "name": "Room 101", "capacity": 30, "status": StatusEnum.AVAILABLE},
    {"id": 2, "code": "R102", "name": "Room 102", "capacity": 20, "status": StatusEnum.AVAILABLE},
    {"id": 3, "code": "R103", "name": "Room 103", "capacity": 40, "status": StatusEnum.MAINTENANCE}
]

room_bookings = [
    {"id": 1, "room_id": 1, "class_name": "Python Basic", "student_count": 25, "date": "2026-07-01", "slot": SlotEnum.MORNING}
]

class RoomSchema(BaseModel):
    code: str
    name: str = Field(..., min_length=1)
    capacity: int = Field(..., gt=0)
    status: StatusEnum

class BookingSchema(BaseModel):
    room_id: int
    class_name: str
    student_count: int = Field(..., gt=0)
    date: str
    slot: SlotEnum

@app.get("/rooms")
def get_rooms(keyword: Optional[str] = None, status: Optional[StatusEnum] = None, min_capacity: Optional[int] = None):
    result = rooms
    if keyword:
        result = [r for r in result if keyword.lower() in r["code"].lower() or keyword.lower() in r["name"].lower()]
    if status:
        result = [r for r in result if r["status"] == status]
    if min_capacity:
        result = [r for r in result if r["capacity"] >= min_capacity]
    return result

@app.post("/rooms", status_code=status.HTTP_201_CREATED)
def create_room(room: RoomSchema):
    if any(r["code"] == room.code for r in rooms):
        raise HTTPException(status_code=400, detail="Room code already exists")
    new_room = {"id": max([r["id"] for r in rooms], default=0) + 1, **room.model_dump()}
    rooms.append(new_room)
    return new_room

@app.post("/room-bookings", status_code=status.HTTP_201_CREATED)
def create_booking(booking: BookingSchema):
    room = next((r for r in rooms if r["id"] == booking.room_id), None)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")

    if room["status"] != StatusEnum.AVAILABLE:
        raise HTTPException(status_code=400, detail="Room is not available")
    
    if booking.student_count > room["capacity"]:
        raise HTTPException(status_code=400, detail="Student count exceeds room capacity")

    if any(b["room_id"] == booking.room_id and b["date"] == booking.date and b["slot"] == booking.slot 
           for b in room_bookings):
        raise HTTPException(status_code=400, detail="Room already booked for this slot")
    
    new_booking = {"id": len(room_bookings) + 1, **booking.model_dump()}
    room_bookings.append(new_booking)
    return new_booking

@app.get("/room-bookings")
def get_bookings():
    return room_bookings