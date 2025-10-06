from pydantic import BaseModel
from typing import List, Optional

# ------------------- CUSTOMER -------------------
class CustomerInfo(BaseModel):
    full_name: str
    email: str
    phone: str
    address: str
    city: str
    province: str
    zip: str
    payment_method: str

class CartItem(BaseModel):
    id: int
    quantity: int

class CheckoutPayload(BaseModel):
    items: List[CartItem]
    customer: CustomerInfo

# ------------------- ITEM -------------------
class ItemBase(BaseModel):
    name: str
    price: float
    category: Optional[str] = None 


class ItemCreate(ItemBase):
    pass

class Item(ItemBase):
    id: int
    class Config:
        from_attributes = True

# ------------------- ORDER -------------------
class OrderBase(BaseModel):
    item_id: int
    quantity: int
    status: str = "pending"

class Order(OrderBase):
    id: int
    total_price: float
    class Config:
        from_attributes = True

class OrderWithName(Order):
    item_name: str
