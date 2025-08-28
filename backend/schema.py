from pydantic import BaseModel
from typing import Optional

class ProductBase(BaseModel):
    name: str
    price: float
    quantity: str

class ProductCreate(ProductBase):
    pass  

class ProductUpdate(ProductBase):
    name: Optional[str] = None
    price: Optional[float] = None
    quantity: Optional[str] = None

class ProductOut(ProductBase):
    id: int

    class Config:
        orm_mode = True


