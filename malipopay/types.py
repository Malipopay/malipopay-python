"""TypedDict definitions for Malipopay request and response types.

These types are provided for editor support and static type checking.
They are compatible with Python 3.8+ via ``typing_extensions``.
"""

from __future__ import annotations

import sys
from typing import Any, Dict, List, Optional, Sequence

if sys.version_info >= (3, 8):
    from typing import Literal, TypedDict
else:
    from typing_extensions import Literal, TypedDict

# ---------------------------------------------------------------------------
# Common
# ---------------------------------------------------------------------------

Environment = Literal["production", "uat"]


class MalipopayConfig(TypedDict, total=False):
    api_key: str
    environment: Environment
    base_url: str
    timeout: float
    retries: int
    webhook_secret: str


class ApiResponse(TypedDict, total=False):
    success: bool
    code: int
    message: str
    data: Any


class ApiErrorResponse(TypedDict, total=False):
    success: bool
    code: int
    message: str
    details: str


class PaginatedResponse(TypedDict, total=False):
    docs: List[Any]
    totalDocs: int
    limit: int
    page: int
    totalPages: int


class PaginationParams(TypedDict, total=False):
    page: int
    limit: int


class SearchParams(PaginationParams, total=False):
    query: str


# ---------------------------------------------------------------------------
# Payments
# ---------------------------------------------------------------------------

PaymentMode = Literal["PAYOUT", "CHARGE", "REFUND"]
Currency = Literal["TZS", "USD", "NGN"]
# Paid: SUCCESSFUL or PAID. PARTIAL: part of the amount has arrived.
# Not paid and closed: FAILED, REJECTED, CUSTOMER_REJECTED, CANCELLED, EXPIRED.
# The others are still open, and can still be paid.
PaymentStatus = Literal[
    "PENDING",
    "PROCESSING",
    "PROCESSED",
    "AWAITING_APPROVAL",
    "APPROVED",
    "SUCCESSFUL",
    "PAID",
    "PARTIAL",
    "FAILED",
    "REJECTED",
    "CUSTOMER_REJECTED",
    "CANCELLED",
    "EXPIRED",
    "SUSPENDED",
]
PaymentMethodType = Literal["MOBILE_MONEY", "BANK", "CARD", "USSD"]


class PaymentMethodDetails(TypedDict, total=False):
    type: PaymentMethodType
    provider: str
    accountNumber: str
    phoneNumber: str
    bankCode: str


class PaymentCustomer(TypedDict, total=False):
    phoneNumber: str
    firstname: str
    lastname: str
    email: str


class InitiatePaymentParams(TypedDict, total=False):
    mode: PaymentMode
    amount: int
    reference: str
    currency: Currency
    paymentMethodDetails: PaymentMethodDetails
    customer: PaymentCustomer


class CollectionParams(TypedDict, total=False):
    reference: str
    description: str
    amount: int
    phoneNumber: str


class DisbursementParams(TypedDict, total=False):
    reference: str
    description: str
    amount: int
    phoneNumber: str


class PayNowParams(TypedDict, total=False):
    amount: int
    reference: str
    env: Literal["PROD", "TEST"]


class ApprovePaymentParams(TypedDict, total=False):
    reference: str
    approved: bool


class CreatePaymentLinkParams(TypedDict, total=False):
    amount: int
    phoneNumber: str


class PaymentReportParams(TypedDict, total=False):
    from_date: str  # mapped to "from"
    to_date: str  # mapped to "to"


class PaymentResponse(TypedDict, total=False):
    customer: PaymentCustomer
    merchantAccountId: str
    mode: str
    reference: str
    amount: int
    currency: str
    link: str
    status: PaymentStatus


class PaymentSearchParams(TypedDict, total=False):
    reference: str
    customerReference: str
    status: PaymentStatus
    mode: PaymentMode
    phone: str
    fullName: str
    dateFrom: str  # first day, like 2027-01-01
    dateTo: str  # last day, included
    page: int
    limit: int


# ---------------------------------------------------------------------------
# Customers
# ---------------------------------------------------------------------------

CustomerType = Literal["INDIVIDUAL", "BUSINESS"]


class CreateCustomerParams(TypedDict, total=False):
    phoneNumber: str
    firstname: str
    lastname: str
    email: str
    type: CustomerType
    address: Dict[str, Any]


class CustomerResponse(TypedDict, total=False):
    _id: str
    phoneNumber: str
    firstname: str
    lastname: str
    email: str
    type: str
    project: str
    deleted: bool
    createdAt: str
    updatedAt: str


class CustomerSearchParams(TypedDict, total=False):
    query: str  # for search; a list does not read it
    phoneNumber: str
    email: str
    dateFrom: str
    dateTo: str
    page: int
    limit: int


# ---------------------------------------------------------------------------
# Invoices
# ---------------------------------------------------------------------------

InvoiceStatus = Literal["DRAFT", "SENT", "PAID", "OVERDUE", "CANCELLED"]


class InvoiceItem(TypedDict, total=False):
    description: str
    quantity: int
    unitPrice: int
    amount: int


class CreateInvoiceParams(TypedDict, total=False):
    customer: str
    items: List[InvoiceItem]
    dueDate: str
    currency: str
    notes: str
    taxRate: int


class RecordPaymentParams(TypedDict, total=False):
    invoiceId: str
    amount: int
    reference: str
    method: str


class ApproveDraftParams(TypedDict, total=False):
    invoiceId: str


class InvoiceResponse(TypedDict, total=False):
    _id: str
    reference: str
    customer: str
    items: List[InvoiceItem]
    subtotal: int
    tax: int
    total: int
    currency: str
    status: InvoiceStatus
    dueDate: str
    notes: str
    project: str
    deleted: bool
    createdAt: str


# ---------------------------------------------------------------------------
# Products
# ---------------------------------------------------------------------------


class CreateProductParams(TypedDict, total=False):
    name: str
    description: str
    price: int
    currency: str
    category: str
    unit: str
    taxable: bool
    active: bool


class ProductResponse(TypedDict, total=False):
    _id: str
    name: str
    description: str
    price: int
    currency: str
    category: str
    unit: str
    taxable: bool
    active: bool
    project: str
    deleted: bool
    createdAt: str
    updatedAt: str


# ---------------------------------------------------------------------------
# Transactions
# ---------------------------------------------------------------------------

TransactionType = Literal["Credit", "Debit"]
TransactionStatus = Literal["PENDING", "COMPLETED", "FAILED"]


class TransactionResponse(TypedDict, total=False):
    _id: str
    reference: str
    amount: int
    type: TransactionType
    status: TransactionStatus
    description: str
    account: str
    currency: str
    project: str
    deleted: bool
    createdAt: str
    updatedAt: str


class TransactionSearchParams(TypedDict, total=False):
    """A text search only. To filter by date or type, use transactions.paginate."""

    query: str
    page: int
    limit: int


# ---------------------------------------------------------------------------
# SMS
# ---------------------------------------------------------------------------


class SendSmsParams(TypedDict, total=False):
    sender: str
    phoneNumber: str
    message: str
    provider: str


class SendBulkSmsParams(TypedDict, total=False):
    sender: str
    phoneNumber: Sequence[str]
    message: str
    provider: str


class ScheduleSmsParams(TypedDict, total=False):
    sender: str
    phoneNumber: Sequence[str]
    message: str
    date: str


class SmsResponse(TypedDict, total=False):
    success: bool
    code: int
    message: str
    data: Any


# ---------------------------------------------------------------------------
# Webhooks
# ---------------------------------------------------------------------------

WebhookEventType = Literal[
    "payment.confirmed",
    "payment.failed",
    "payment.refunded",
    "payout.approved",
    "payout.confirmed",
    "payout.failed",
    "deposit.received",
    "invoice.created",
    "invoice.updated",
    "invoice.paid",
    "invoice.cancelled",
    "sms.delivered",
    "sms.failed",
]


class WebhookEvent(TypedDict, total=False):
    """One message from Malipopay. Every field is at the top level."""

    event: str  # a WebhookEventType, or a newer name this version does not know
    reference: str
    customerReference: Optional[str]
    status: str
    amount: int  # what has been paid so far, or was sent or refunded; 0 when nothing was
    type: str  # the kind of payment, such as CHARGE or PAYOUT; not the event
    merchantAccountId: str
    customer: Optional[Dict[str, Any]]
    transactionId: str
    timestamp: str  # yyyymmddHHMMss
    service: str
    message: str
    code: int
    channel: str  # money in only: CARD, MOBILE, BANK or MIXED
    collections: List[Dict[str, Any]]
    invoice: Dict[str, Any]
    deposit: Dict[str, Any]
    payloadSignature: str  # an older signature; use the header


# ---------------------------------------------------------------------------
# References
# ---------------------------------------------------------------------------


class BankItem(TypedDict, total=False):
    name: str
    country: str
    contact: Dict[str, Any]
    address: Dict[str, Any]


class CurrencyItem(TypedDict, total=False):
    code: str
    name: str
    symbol: str


class CountryItem(TypedDict, total=False):
    code: str
    name: str
    dialCode: str
