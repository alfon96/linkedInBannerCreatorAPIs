from typing import Union
from fastapi import FastAPI
from app.routers.user.users_public import users_public_router
from app.routers.user.users_account import users_account_router
from app.routers.user.users_actions import users_actions_router

app = FastAPI()
app.include_router(users_public_router)
app.include_router(users_account_router)
app.include_router(users_actions_router)


@app.get("/")
def read_root():
    return {"Hello": "World"}


@app.get("/items/{item_id}")
def read_item(item_id: int, q: Union[str, None] = None):
    return {"item_id": item_id, "q": q}
