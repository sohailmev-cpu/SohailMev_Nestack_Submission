
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.auth import router as auth_router
from app.records import router as records_router


# Create FastAPI application
app = FastAPI(
    title="Nestack Secure Records API",
    description="A secure API for managing user records",
    version="1.0.0"
)


# Convert request validation errors from HTTP 422 to HTTP 400
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):
    return JSONResponse(
        status_code=400,
        content={
            "detail": "Invalid request data."
        }
    )


# Register API routers
app.include_router(auth_router)
app.include_router(records_router)


# Root endpoint
@app.get("/")
def home():
    return {
        "message": "Welcome to Nestack Secure Records API",
        "status": "Running"
    }


# Health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
