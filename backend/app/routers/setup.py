"""Trình thiết lập 5 bước: mẫu có sẵn và xem trước hóa đơn mẫu.

Yêu cầu: FR-SET-01. Phụ trách: Tuấn.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import HouseholdContext, require_household_member
from app.core.database import get_db
from app.repositories.fees_repository import FeesRepository
from app.repositories.households_repository import HouseholdsRepository
from app.repositories.meters_repository import MetersRepository
from app.schemas.payment_info import BankOut
from app.schemas.setup import PresetsOut, PreviewIn, PreviewOut
from app.services.bank_catalog import BANKS
from app.services.setup_service import SetupService, get_presets

router = APIRouter(prefix="/setup", tags=["setup"])


def get_service(db: Session = Depends(get_db)) -> SetupService:
    return SetupService(HouseholdsRepository(db), FeesRepository(db), MetersRepository(db))


@router.get("/presets", response_model=PresetsOut)
def presets(_: HouseholdContext = Depends(require_household_member)):
    return get_presets()


@router.get("/banks", response_model=list[BankOut])
def banks(_: HouseholdContext = Depends(require_household_member)):
    """Ngân hàng chọn khi cài tài khoản nhận tiền (mã VietQR cần mã số ngân hàng)."""
    return [BankOut(code=b.code, name=b.name) for b in BANKS]


@router.post("/preview-invoice", response_model=PreviewOut)
def preview_invoice(
    data: PreviewIn, ctx: HouseholdContext = Depends(require_household_member), svc: SetupService = Depends(get_service)
):
    return svc.preview_invoice(ctx.household_id, data)
