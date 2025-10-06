from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session, joinedload
from typing import List
import models, schemas
from database import get_db, init_db, engine, Base
from sqlalchemy import func

app = FastAPI(title="Edrian & KrisTinedahan 🛒")

# ---------- CORS ----------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:8000"],  # Django frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------- DB Init ----------
init_db()

Base.metadata.create_all(bind=engine)

# ---------- ROOT ----------
@app.get("/")
def root():
    return {"message": "Welcome to Edrian & KrisTinedahan 🛍️"}


#NEW ACT

# 1. Total revenue per category
@app.get("/ecom/totalrevenue")
def get_total_revenue(db: Session = Depends(get_db)):
    results = (
        db.query(models.Item.category, func.sum(models.Order.total_price).label("total_revenue"))
        .join(models.Order, models.Item.id == models.Order.item_id)
        .group_by(models.Item.category)
        .all()
    )

    if not results:
        raise HTTPException(status_code=404, detail="No revenue data found ❌")

    return [
        {"product_category": category, "total_revenue": float(total)}
        for category, total in results
    ]


# 2. Least desirable product (based on sold quantity)
@app.get("/ecom/leastdesirable")
def get_least_desirable(db: Session = Depends(get_db)):
    result = (
        db.query(models.Item.name, func.sum(models.Order.quantity).label("total_sold"))
        .join(models.Order, models.Item.id == models.Order.item_id)
        .group_by(models.Item.name)
        .order_by(func.sum(models.Order.quantity).asc())
        .first()
    )

    if not result:
        raise HTTPException(status_code=404, detail="No product sales found ❌")

    return {"product_name": result[0], "sold_quantity": int(result[1])}




# ---------- ITEMS ----------
@app.get("/items", response_model=List[schemas.Item])
def get_all_items(db: Session = Depends(get_db)):
    return db.query(models.Item).all()

@app.get("/items/get", response_model=schemas.Item)
def get_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found ❌")
    return item

@app.put("/items/add_stock", response_model=schemas.Item)
def add_stock(item_id: int, quantity: int = Query(..., gt=0), db: Session = Depends(get_db)):
    item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found ❌")
    item.stock += quantity
    db.commit()
    db.refresh(item)
    return item

# ---------- ORDERS (Stock-free) ----------
@app.post("/orders")
def create_order(payload: schemas.CheckoutPayload, db: Session = Depends(get_db)):
    try:
        for item in payload.items:
            db_item = db.query(models.Item).filter(models.Item.id == item.id).first()
            if not db_item:
                raise HTTPException(status_code=404, detail=f"Item {item.id} not found ❌")

            new_order = models.Order(
                item_id=item.id,
                quantity=item.quantity,
                status="pending",
                total_price=item.quantity * db_item.price,
                full_name=payload.customer.full_name,
                email=payload.customer.email,
                phone=payload.customer.phone,
                address=payload.customer.address,
                city=payload.customer.city,
                province=payload.customer.province,
                zip=payload.customer.zip,
                payment_method=payload.customer.payment_method
            )
            db.add(new_order)
        db.commit()
        return {"message": "Order placed successfully ✅"}
    except Exception as e:
        import traceback
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/orders", response_model=List[schemas.OrderWithName])
def get_all_orders(db: Session = Depends(get_db)):
    orders = db.query(models.Order).options(joinedload(models.Order.item)).all()
    return [
        schemas.OrderWithName(
            id=o.id,
            item_id=o.item_id,
            item_name=o.item.name if o.item else "No item",
            quantity=o.quantity,
            status=o.status,
            total_price=o.total_price
        ) for o in orders
    ]


@app.get("/orders/get", response_model=schemas.OrderWithName)
def get_order(order_id: int, db: Session = Depends(get_db)):
    order = db.query(models.Order).options(joinedload(models.Order.item)).filter(models.Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found ❌")
    return schemas.OrderWithName(
        id=order.id,
        item_id=order.item_id,
        item_name=order.item.name if order.item else "No item",
        quantity=order.quantity,
        status=order.status,
        total_price=order.total_price
    )


@app.put("/orders/update", response_model=schemas.Order)
def update_order(order_id: int, quantity: int, status: str = Query("pending", enum=["pending","paid","shipped","cancelled"]), db: Session = Depends(get_db)):
    order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found ❌")
    
    db_item = db.query(models.Item).filter(models.Item.id == order.item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found ❌")

    order.quantity = quantity
    order.status = status
    order.total_price = quantity * db_item.price

    db.commit()
    db.refresh(order)
    return order


@app.delete("/orders/delete", response_model=schemas.Order)
def delete_order(order_id: int, db: Session = Depends(get_db)):
    order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found ❌")
    
    db.delete(order)
    db.commit()
    return order


@app.delete("/orders/delete_all")
def delete_all_orders(db: Session = Depends(get_db)):
    orders = db.query(models.Order).all()
    if not orders:
        raise HTTPException(status_code=404, detail="No orders found ❌")
    
    for order in orders:
        db.delete(order)
    db.commit()
    return {"message": "All orders deleted ✅"}

@app.post("/items/add", response_model=schemas.Item)
def add_item(payload: schemas.ItemCreate, db: Session = Depends(get_db)):
    """
    Add a new item to the store_product table.
    Prevents duplicate names and ensures valid data before saving.
    """

    # 1️⃣ Check if an item with the same name already exists
    existing_item = db.query(models.Item).filter(models.Item.name == payload.name).first()
    if existing_item:
        raise HTTPException(
            status_code=400,
            detail=f"❌ Item '{payload.name}' already exists in the database."
        )

    # 2️⃣ Create a new item (category is optional)
    new_item = models.Item(
        name=payload.name.strip(),       # remove extra spaces
        price=payload.price,
        category=payload.category or "Uncategorized"  # default if none provided
    )

    # 3️⃣ Save new item to database
    db.add(new_item)
    db.commit()
    db.refresh(new_item)

    # 4️⃣ Return the newly created item (FastAPI auto-converts it to JSON)
    return new_item