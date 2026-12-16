"""Nền chung cho repository: phiên DB, audit log, commit. Mọi truy vấn nghiệp vụ ở lớp con PHẢI lọc household_id."""

from sqlalchemy.orm import Session

from app.models import AuditLog


class BaseRepository:
    def __init__(self, db: Session):
        self.db = db

    def add_audit_log(
        self,
        household_id: int | None,
        user_id: int | None,
        action: str,
        table_name: str,
        record_id: int | None,
        before: dict | None = None,
        after: dict | None = None,
    ) -> None:
        self.db.add(
            AuditLog(
                household_id=household_id,
                user_id=user_id,
                action=action,
                table_name=table_name,
                record_id=record_id,
                before_value=before,
                after_value=after,
            )
        )

    def flush(self) -> None:
        self.db.flush()

    def commit(self) -> None:
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()
