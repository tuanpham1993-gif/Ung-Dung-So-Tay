"""Nạp mọi model để Alembic thấy. Phụ trách: Tuấn – skill sotay-database-schema.

Bảng theo SRS mục 5 – mỗi file một nhóm:
- household.py    : households, users, memberships
- structure.py    : buildings, floors, rooms
- tenancy.py      : tenancies, vehicle_types, tenancy_vehicles
- fee.py          : fee_templates, room_fees, fee_price_history
- meter.py        : meters, meter_rooms, utility_bills, meter_readings
- billing.py      : billing_periods, invoices, invoice_lines
- payment.py      : payments, bank_transactions
- expense.py      : expense_books, categories, transactions
- subscription.py : subscriptions, subscription_payments
- system.py       : notifications, audit_logs
"""

from app.models.base import Base  # noqa: F401
from app.models.billing import BillingPeriod, Invoice, InvoiceLine  # noqa: F401
from app.models.fee import FeePriceHistory, FeeTemplate, RoomFee  # noqa: F401
from app.models.household import Household, Membership, User  # noqa: F401
from app.models.meter import Meter, MeterReading, MeterRoom, UtilityBill  # noqa: F401
from app.models.payment import Payment  # noqa: F401
from app.models.structure import Building, Floor, Room, RoomCategory  # noqa: F401
from app.models.system import AuditLog  # noqa: F401
from app.models.tenancy import Tenancy, TenancyVehicle, VehicleType  # noqa: F401
