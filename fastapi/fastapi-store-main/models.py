from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class Item(Base):
    __tablename__ = "store_product"  # Django Product table
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    category = Column(String, nullable=True)   # 👈 Add this

class Order(Base):
    __tablename__ = "store_order"  # Django Order table
    id = Column(Integer, primary_key=True, index=True)
    item_id = Column(Integer, ForeignKey("store_product.id"))
    item = relationship("Item", foreign_keys=[item_id])
    quantity = Column(Integer)
    status = Column(String, default="pending")
    total_price = Column(Float)

    # Customer info
    full_name = Column(String)
    email = Column(String)
    phone = Column(String)
    address = Column(String)
    city = Column(String)
    province = Column(String)
    zip = Column(String)
    payment_method = Column(String)
