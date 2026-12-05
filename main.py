from typing import Annotated

from fastapi import FastAPI, HTTPException, Depends
import uvicorn

from data_base import *
from models import User, Base
from shemas import UserCreate, UserResponse, UserResponsePs 

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


app = FastAPI()

SessionDep = Annotated[AsyncSession, Depends(get_session)]


@app.post("/setup_database", tags=["Data Base"], summary="Setup Data Base", status_code=200)
async def setup_database():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    return {"ok": True}

@app.post(
    "/users",
    tags=["Users"],
    summary="Create new User",
    status_code=200,
    response_model=UserResponsePs
)
async def create_user(session: SessionDep, data: UserCreate):
    new_user = User(
        name = data.name,
        age = data.age,
        password = data.password
    )

    session.add(new_user)
    await session.commit()
    await session.refresh(new_user)

    return new_user

@app.get(
    "/users",
    tags=["Users"],
    summary="Get all users",
    status_code=200,
    response_model= list[UserResponse]
)
async def get_users(session: SessionDep):
    query = select(User)
    result = await session.execute(query)

    users = result.scalars().all()

    if not users:
        raise HTTPException(404, "Not found Users")
    
    return users

@app.put(
    "/users/put/{id}",
    tags=["Users"],
    response_model=UserResponsePs,
    status_code=200
)
async def update_user(session: SessionDep, data: UserCreate, id: int):
    query = select(User).where(User.id == id)
    result = await session.execute(query)

    user = result.scalar_one_or_none()

    if user is None:
        raise HTTPException(404, "Not found user")
    
    user.name = data.name
    user.age = data.age
    user.password = data.password

    await session.commit()
    await session.refresh(user)
    
    return user

@app.delete(
    "/users/delete/{id}",
    tags=["Users"],
    summary="Delete user",
    status_code=200
)
async def delete_user(session: SessionDep, id: int):
    query = select(User)
    result = await session.execute(query)

    user = result.scalar_one_or_none()

    if user is None:
        raise HTTPException(404, "Not found user")
    
    await session.delete(user)
    await session.commit()

    return "User delete"

@app.get(
    "/users/find/{id}",
    tags=["Users"],
    summary="find user by id",
    response_model=UserResponse,
    status_code=200
)
async def find_user_by_id(session: SessionDep, id: int):
    query = select(User).where(User.id == id)
    result = await session.execute(query)

    user = result.scalar_one_or_none()

    if user is None:
        raise HTTPException(404, "Not found user")
    
    return user



if __name__=="__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000, 
        reload=True
)