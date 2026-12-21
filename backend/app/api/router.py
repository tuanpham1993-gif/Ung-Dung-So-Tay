from fastapi import APIRouter

from app.routers import (
    admin_units,
    auth,
    billing,
    expenses,
    fees,
    households,
    meters,
    notifications,
    payments,
    public_invoices,
    reports,
    setup,
    subscriptions,
    tenancies,
    tenant_portal,
    webhooks,
)

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(admin_units.router)
api_router.include_router(households.router)
api_router.include_router(fees.router)
api_router.include_router(meters.router)
api_router.include_router(setup.router)
api_router.include_router(tenancies.router)
api_router.include_router(billing.router)
api_router.include_router(payments.router)
api_router.include_router(public_invoices.router)
api_router.include_router(tenant_portal.router)
api_router.include_router(expenses.router)
api_router.include_router(subscriptions.router)
api_router.include_router(notifications.router)
api_router.include_router(reports.router)
api_router.include_router(webhooks.router)
