from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.routers import auth, events, bookings, categories

app = FastAPI(
    title="Event Ticket Booking API",
    version="1.0.0",
    description="REST API for event discovery, ticket booking and cancellation."
)

app.include_router(categories.router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(events.router)
app.include_router(bookings.router)
app.include_router(categories.router)

@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}