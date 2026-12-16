"""Truy vấn tài khoản, hộ, vai trò trong hộ.

Yêu cầu: FR-AUTH-01..05. Phụ trách: Tuấn.
users không có household_id (một người có thể thuộc nhiều hộ);
mọi truy vấn memberships PHẢI có household_id hoặc user_id của người gọi.
"""

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models import AuditLog, Household, Membership, User


class AuthRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_user(self, user_id: int) -> User | None:
        return self.db.get(User, user_id)

    def find_user_by_login(self, login: str) -> User | None:
        """login đã chuẩn hóa: khớp tên đăng nhập, số điện thoại hoặc email."""
        stmt = select(User).where(or_(User.username == login, User.phone == login, User.email == login))
        return self.db.scalars(stmt).first()

    def login_taken(self, *identifiers: str | None) -> bool:
        return any(i and self.find_user_by_login(i) for i in identifiers)

    def add_user(self, **fields) -> User:
        user = User(**fields)
        self.db.add(user)
        self.db.flush()
        return user

    def add_household(self, name: str) -> Household:
        household = Household(name=name)
        self.db.add(household)
        self.db.flush()
        return household

    def add_membership(self, user_id: int, household_id: int, role: str, can_edit: bool) -> Membership:
        membership = Membership(user_id=user_id, household_id=household_id, role=role, can_edit=can_edit)
        self.db.add(membership)
        self.db.flush()
        return membership

    def list_memberships(self, user_id: int) -> list[Membership]:
        return list(self.db.scalars(select(Membership).where(Membership.user_id == user_id)))

    def get_membership(self, user_id: int, household_id: int) -> Membership | None:
        stmt = select(Membership).where(Membership.user_id == user_id, Membership.household_id == household_id)
        return self.db.scalars(stmt).first()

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

    def commit(self) -> None:
        self.db.commit()
