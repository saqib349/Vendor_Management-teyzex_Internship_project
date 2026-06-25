# Vendor Management & Quotation System

A full-stack solution for organizations to efficiently manage vendors, create quotation requests, receive response quotations, and compare Proposals through a centralized platform.

## Features

- **Vendor Management**: CRUD operations, search, and filtered views.
- **Quotation Management**: Create requests, track status (Pending/Approved/Rejected).
- **Comparison Engine**: Side-by-side comparison of vendor proposals with cost-effective recommendations.
- **Activity Logging**: Persistent auditing of all critical actions in the system.
- **Authentication**: JWT-based secure login with role-based access (Admin).
- **Premium UI**: Modern, responsive design with support for **Dark Mode**.
- **Reporting**: Exporting quotation comparisons to **PDF**.

## Tech Stack

- **Backend**: FastAPI (Python), SQLAlchemy ORM, PostgreSQL/SQLite.
- **Frontend**: React (JS), Tailwind CSS, Lucide Icons.
- **Auth**: PyJWT, Passlib (bcrypt).

## Getting Started

### Backend Setup
1. Navigate to the `backend` folder.
2. Activate the virtual environment: `.\venv\Scripts\activate` (Windows).
3. Install dependencies: `pip install -r requirements.txt`. (Note: Manual installs like `reportlab` and `PyJWT` were added).
4. Run the server: `uvicorn main:app --reload`.
5. Initialize Admin: `python create_admin.py` or use the `/api/auth/setup-admin` endpoint.

### Frontend Setup
1. Navigate to the `frontend/vendor_system` folder.
2. Install dependencies: `npm install`.
3. Run the app: `npm start`.

## Credentials
- **Default Admin**: `saqib` / `admin123`

## Documentation
For manual verification steps and feature details, see the `walkthrough.md` in the brain artifacts or contact the developer.
