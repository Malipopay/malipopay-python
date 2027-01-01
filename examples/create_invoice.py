"""Example: make an invoice, and record a payment in cash."""

from malipopay import Malipopay

client = Malipopay("your-api-key")


def main() -> None:
    # The customer is saved by itself, by phone number
    invoice = client.invoices.create({
        "type": "INVOICE",  # leave it out to make a draft
        "customer": {
            "firstname": "Juma",
            "lastname": "Bakari",
            "phoneNumber": "255712345678",
        },
        "items": [
            {"name": "Website", "description": "Website development", "quantity": 1, "unit_price": 2000000, "tax_code": 1},
            {"name": "Hosting", "description": "Hosting, per month", "quantity": 12, "unit_price": 50000, "tax_code": 1},
        ],
        "due_date": "2027-02-15",
        "notes": "Thank you for your business",
    })
    print(f"Invoice: {invoice['invoice_no']}")
    print(f"Total: {invoice['total']}")

    # The customer paid a part in cash
    client.invoices.record_payment({
        "invoice_no": invoice["invoice_no"],
        "amount": 500000,
        "channel": "CASH",
    })


if __name__ == "__main__":
    main()
