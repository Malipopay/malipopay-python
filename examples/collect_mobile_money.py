"""Example: Collect a mobile money payment."""

from malipopay import Malipopay, AuthenticationError, ValidationError

client = Malipopay("your-api-key")


def collect_payment() -> None:
    try:
        # Collect payment via mobile money (M-Pesa, Airtel Money, etc.)
        payment = client.payments.collect({
            "description": "Order #1234",
            "amount": 10000,
            "phoneNumber": "255712345678",
        })
        print(f"Payment initiated: {payment['reference']}")
        print(f"Status: {payment['status']}")

        # Verify payment status
        status = client.payments.verify(payment["reference"])
        print(f"Verified status: {status['status']}")

    except AuthenticationError:
        print("Invalid API key. Check your credentials.")
    except ValidationError as e:
        print(f"Validation error: {e.message}")


if __name__ == "__main__":
    collect_payment()
