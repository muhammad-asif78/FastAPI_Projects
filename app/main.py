# app/main.py
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import users, appointments
from app.auth import auth_router
from app.dependencies.auth import get_current_user, require_role  # import token-based auth dependencies

app = FastAPI(
    title="Clinic Management System",
    description="API for managing users, appointments with role-based access",
    version="1.0.0"
)

# Allow all origins for simplicity (you can restrict to your frontend domains)
origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_router.router)  # token-related endpoints if any
app.include_router(users.router, prefix="/api/v1")
app.include_router(appointments.router, prefix="/api/v1")

# Root endpoint
@app.get("/")
def root():
    return {"message": "Welcome to the Clinic Management System API!"}

@app.get("/profile")
def profile(current_user: dict = Depends(get_current_user)):
    """
    Returns the current logged-in user info based on the provided token.
    """
    return {
        "message": f"Hello {current_user['email']}!",
        "user_id": current_user["id"],
        "role": current_user["role"]
    }

@app.get("/admin")
def admin_area(current_user: dict = Depends(require_role(["admin"]))):
    return {"message": f"Welcome Admin {current_user['email']}!"}
