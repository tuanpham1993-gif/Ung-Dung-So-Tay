"""Repository giả lưu trong bộ nhớ, để kiểm thử service và phân quyền khi chưa có Postgres."""

from datetime import UTC, datetime
from itertools import count
from types import SimpleNamespace

from app.models import Membership, User


class FakeAuthRepository:
    def __init__(self):
        self.users: dict[int, User] = {}
        self.memberships: list[Membership] = []
        self.audit: list[dict] = []
        self.households: dict[int, SimpleNamespace] = {}
        self._ids = count(1)

    def get_user(self, user_id):
        return self.users.get(user_id)

    def find_user_by_login(self, login):
        return next((u for u in self.users.values() if login in (u.username, u.phone, u.email)), None)

    def login_taken(self, *identifiers):
        return any(i and self.find_user_by_login(i) for i in identifiers)

    def add_user(self, **fields):
        defaults = dict(
            username=None,
            phone=None,
            email=None,
            status="active",
            is_system_admin=False,
            must_change_password=False,
            failed_login_count=0,
            locked_until=None,
            token_version=0,
        )
        user = User(id=next(self._ids), **{**defaults, **fields})
        self.users[user.id] = user
        return user

    def add_household(self, name):
        h = SimpleNamespace(id=next(self._ids), name=name)
        self.households[h.id] = h
        return h

    def add_membership(self, user_id, household_id, role, can_edit):
        m = Membership(id=next(self._ids), user_id=user_id, household_id=household_id, role=role, can_edit=can_edit)
        self.memberships.append(m)
        return m

    def list_memberships(self, user_id):
        return [m for m in self.memberships if m.user_id == user_id]

    def get_membership(self, user_id, household_id):
        return next((m for m in self.memberships if m.user_id == user_id and m.household_id == household_id), None)

    def add_audit_log(self, household_id, user_id, action, table_name, record_id, before=None, after=None):
        self.audit.append(
            dict(
                household_id=household_id,
                user_id=user_id,
                action=action,
                table_name=table_name,
                record_id=record_id,
                before=before,
                after=after,
                at=datetime.now(UTC),
            )
        )

    def commit(self):
        pass
