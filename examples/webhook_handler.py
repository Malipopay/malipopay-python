"""Example: Handle Malipopay webhooks with Flask."""

from flask import Flask, request, jsonify

from malipopay import Malipopay, MalipopayError

app = Flask(__name__)

client = Malipopay(
    "your-api-key",
    webhook_secret="whsec_your_secret",
)


@app.route("/webhooks", methods=["POST"])
def handle_webhook():
    try:
        event = client.webhooks.construct_event(
            payload=request.get_data(as_text=True),
            signature=request.headers.get("x-malipopay-signature", ""),
        )
    except MalipopayError as e:
        print(f"Webhook error: {e.message}")
        return jsonify({"error": str(e)}), 400

    event_type = event["type"]
    data = event["data"]

    if event_type == "payment.completed":
        print(f"Payment completed: {data.get('reference')}")
        # Update your order status, send receipt, etc.

    elif event_type == "payment.failed":
        print(f"Payment failed: {data.get('reference')}")
        # Notify customer, retry, etc.

    elif event_type == "collection.completed":
        print(f"Collection completed: {data.get('reference')}")

    elif event_type == "disbursement.completed":
        print(f"Disbursement completed: {data.get('reference')}")

    elif event_type == "invoice.paid":
        print(f"Invoice paid: {data.get('reference')}")

    else:
        print(f"Unhandled event type: {event_type}")

    return jsonify({"received": True})


if __name__ == "__main__":
    app.run(port=3000, debug=True)
