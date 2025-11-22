from fastapi import APIRouter, Depends
# Util
from app.utils import validate_token

# Define route
production_router = APIRouter()

@production_router.post("/dummy_test")
async def validate_access_token(token :str = Depends(validate_token)):
    return {"message": "Key Correct!"}