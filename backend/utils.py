from sqlalchemy.orm import Session
from models import models

def log_activity(db: Session, action: str, entity_type: str, entity_id: str, message: str):
    log = models.ActivityLog(
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        message=message
    )
    db.add(log)
    # Commit is usually handled by the caller
