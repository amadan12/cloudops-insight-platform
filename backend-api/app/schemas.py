from pydantic import BaseModel
from typing import Optional

class JobCreate(BaseModel):
    name: str
    input_path: Optional[str] = None

class JobResponse(BaseModel):
    id: int
    name: str
    status: str
    input_path: Optional[str] = None
    result: Optional[str] = None

    class Config:
        from_attributes = True