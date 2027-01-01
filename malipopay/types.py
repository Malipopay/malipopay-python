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

PaymentMode = Literal["PAYOUT", "CHARGE"]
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
PaymentMethodType = str  # the exact method, such as MPESA_TZ_PUSH or CARD


class PaymentMethodDetails(TypedDict, total=False):
    type: PaymentMethodType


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
    amountType: Literal["FULL", "FIXED", "FLEXIBLE"]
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
    customer: Dict[str, str]  # mno and phoneNumber; the server needs it


class ApprovePaymentParams(TypedDict, total=False):
    reference: str
    approved: bool


class CreatePaymentLinkParams(TypedDict, total=False):
    amount: int
    phoneNumber: str
    description: str
    reference: str  # your own; it comes back as customerReference
    amountType: Literal["FULL", "FIXED", "FLEXIBLE"]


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

class CreateCustomerParams(TypedDict, total=False):
    phoneNumber: str
    firstname: str
    lastname: str
    email: str
    business_name: str
    billingAddress: Dict[str, str]  # address_1, address_2, city, state, postcode, country


class CustomerResponse(TypedDict, total=False):
    _id: str
    phoneNumber: str
    firstname: str
    lastname: str
    email: str
    business_name: str
    customer_no: str
    mno: str  # the mobile network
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

InvoiceStatus = Literal[
    "CREATED",
    "DRAFT",
    "AWAITING_APPROVAL",
    "APPROVED",
    "OPENED",
    "VIEWED",
    "OVERDUE",
    "PAID",
    "REJECTED",
    "CUSTOMER_REJECTED",
    "CANCELLED",
    "FAILED",
]


class InvoiceItem(TypedDict, total=False):
    name: str  # the name of the product or service
    description: str  # the text on the invoice
    quantity: float
    unit_price: float  # includes VAT, unless price_includes_vat is False
    tax_code: int  # the tax class: 1 to 5, for A to E
    item_code: str  # a product_no; without it, the line is also saved as a new product
    discount: float
    price_includes_vat: bool


class InvoiceCustomer(TypedDict, total=False):
    """Found by phone number, or saved when it is new."""

    firstname: str
    lastname: str
    phoneNumber: str
    email: str
    business_name: str


class CreateInvoiceParams(TypedDict, total=False):
    type: Literal["INVOICE", "DRAFT", "PROFORMA"]  # DRAFT when you leave it out
    customer: InvoiceCustomer
    items: List[InvoiceItem]
    due_date: str  # like 2027-02-15
    invoice_date: str
    currency: str
    notes: str
    footer: str


class RecordPaymentParams(TypedDict, total=False):
    """Name the invoice by ``invoice_no`` or by ``invoice_id``."""

    invoice_no: str
    invoice_id: str
    amount: float  # not more than what is still owed
    channel: str  # how the money came, such as CASH
    reference: str
    paidAt: str
    note: str


class ApproveDraftParams(TypedDict, total=False):
    invoice_id: str
    type: Literal["INVOICE"]


class InvoiceResponse(TypedDict, total=False):
    _id: str
    invoice_no: str
    type: str
    customer: Dict[str, Any]
    items: List[InvoiceItem]
    total: float
    tax_amount: float
    net_amount: float
    amount_due: float
    amount_paid: float
    currency: str
    status: InvoiceStatus
    payment_status: Literal["UNPAID", "PARTIAL", "PAID"]
    invoice_date: str
    due_date: str
    notes: str
    createdAt: str


# ---------------------------------------------------------------------------
# Products
# ---------------------------------------------------------------------------


class CreateProductParams(TypedDict, total=False):
    name: str
    unit_price: float
    description: str
    product_type: Literal["product", "service", "event"]
    category: str
    salesTax: str  # the id of a sales tax
    is_sold: bool
    is_bought: bool


class UpdateProductParams(CreateProductParams, total=False):
    productId: str


class ProductResponse(TypedDict, total=False):
    _id: str
    product_no: str
    name: str
    description: str
    unit_price: float
    product_type: str
    category: str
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
