from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database.session import engine, Base
from routers import vendor_router, quotation_router, dashboard_router, auth_router

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Vendor Management & Quotation System")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "Welcome to Vendor Management & Quotation System API"}

# Include routers
app.include_router(vendor_router.router, prefix="/api/vendors", tags=["Vendors"])
app.include_router(quotation_router.router, prefix="/api/quotations", tags=["Quotations"])
app.include_router(dashboard_router.router, prefix="/api/dashboard", tags=["Dashboard"])
app.include_router(auth_router.router, prefix="/api/auth", tags=["Dashboard"])
