from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
from typing import Optional

app = FastAPI(title="My API", version="1.0.0")

items_db = {}

class Item(BaseModel):
    name: str
    description: Optional[str] = None

class ItemUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None

@app.post("/items/")
async def create_item(item: Item):
    if item.name in items_db:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Item already exists"
        )
    items_db[item.name] = item
    return item

@app.get("/items/{name}")
async def read_item(name: str):
    if name not in items_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found"
        )
    return items_db[name]

@app.delete("/items/{name}")
async def delete_item(name: str):
    """Удаление элемента по имени"""
    if name not in items_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found"
        )
    deleted_item = items_db.pop(name)
    return {"message": f"Item '{name}' deleted", "item": deleted_item}

@app.patch("/items/{name}")
async def update_item(name: str, item_update: ItemUpdate):
    if name not in items_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found"
        )
    
    current_item = items_db[name]
    update_data = item_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(current_item, field, value)
    items_db[name] = current_item
    return current_item

@app.get("/items/")
async def list_items():
    return list(items_db.values())

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)