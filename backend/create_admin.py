from database.session import get_db
from models.models import User
from passlib.context import CryptContext

db = get_db()

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

admin = User(
    username="admin",
    hashed_password=pwd_context.hash("admin123"),
    role="admin"
)

db.add(admin)
db.commit()

print("Admin created successfully")