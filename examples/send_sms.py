"""Example: Send SMS messages via Malipopay."""

from malipopay import Malipopay

client = Malipopay("your-api-key")


def send_single_sms() -> None:
    """Send a single SMS message."""
    result = client.sms.send({
        "sender": "MALIPOPAY",
        "phoneNumber": "255712345678",
        "message": "Your payment of TZS 10,000 was received. Reference: PAY-abc123",
    })
    print(f"SMS sent: {result}")


def send_bulk_sms() -> None:
    """Send SMS to multiple recipients."""
    result = client.sms.send_bulk({
        "sender": "MALIPOPAY",
        "phoneNumber": [
            "255712345678",
            "255713456789",
            "255714567890",
        ],
        "message": "Special offer! Get 20% off your next transaction. Valid until end of month.",
    })
    print(f"Bulk SMS sent: {result}")


def schedule_sms() -> None:
    """Schedule an SMS for later delivery."""
    result = client.sms.schedule({
        "sender": "MALIPOPAY",
        "phoneNumber": ["255712345678"],
        "message": "Reminder: Your invoice INV-001 is due tomorrow.",
        "date": "2026-04-13T08:00:00Z",
    })
    print(f"SMS scheduled: {result}")


if __name__ == "__main__":
    send_single_sms()
    send_bulk_sms()
    schedule_sms()
