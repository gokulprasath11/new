from fastapi import FastAPI, HTTPException
from sqlalchemy import create_engine
from app.database import database, DATABASE_URL
from app import models, schemas

app = FastAPI()


engine = create_engine(
    DATABASE_URL.replace("+aiosqlite", ""),  
    connect_args={"check_same_thread": False},
)

# Use engine object here:
models.metadata.create_all(bind=engine)
# ==========================
@app.get("/")
def root():
    return {"message": "Welcome to the FastAPI application!"}

async def startup():
    if not database.is_connected:
        await database.connect()

@app.on_event("shutdown")
async def shutdown():
    if database.is_connected:
        await database.disconnect()


@app.post("/items/", response_model=schemas.ItemRead)
async def create_item(item: schemas.ItemCreate):
    query = models.items.insert().values(name=item.name, description=item.description)
    item_id = await database.execute(query)
    return {**item.dict(), "id": item_id}


@app.get("/items/{item_id}", response_model=schemas.ItemRead)
async def read_item(item_id: int):
    query = models.items.select().where(models.items.c.id == item_id)
    row = await database.fetch_one(query)
    if not row:
        raise HTTPException(status_code=404, detail="Item not found")
    return row


@app.get("/items/", response_model=list[schemas.ItemRead])
async def read_items():
    query = models.items.select()
    rows = await database.fetch_all(query)
    return rows



