"""Example: Create and manage an invoice."""

from malipopay import Malipopay

client = Malipopay("your-api-key")


def create_and_manage_invoice() -> None:
    # Create a customer first
    customer = client.customers.create({
        "phoneNumber": "255712345678",
        "firstname": "John",
        "lastname": "Doe",
        "email": "john@example.com",
    })
    print(f"Customer created: {customer['_id']}")

    # Create an invoice
    invoice = client.invoices.create({
        "customer": customer["_id"],
        "items": [
            {"description": "Web Development", "quantity": 1, "unitPrice": 500000},
            {"description": "Hosting (1 year)", "quantity": 1, "unitPrice": 120000},
        ],
        "dueDate": "2026-05-01",
        "currency": "TZS",
        "taxRate": 18,
        "notes": "Payment due within 30 days",
    })
    print(f"Invoice created: {invoice['reference']}")
    print(f"Total: {invoice['total']} {invoice['currency']}")

    # Record a payment against the invoice
    client.invoices.record_payment({
        "invoiceId": invoice["_id"],
        "amount": 620000,
        "reference": "PAY-abc123",
        "method": "mobile_money",
    })
    print("Payment recorded against invoice")

    # Get next invoice number
    next_no = client.invoices.next_invoice_no()
    print(f"Next invoice number: {next_no}")


if __name__ == "__main__":
    create_and_manage_invoice()
