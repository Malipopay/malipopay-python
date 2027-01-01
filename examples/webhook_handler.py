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

    name = event["event"]
    reference = event["reference"]

    if name == "payment.confirmed":
        # status is PARTIAL when only part of the amount has arrived.
        print(f"Paid: {reference}, {event['amount']}, {event['status']}")

    elif name == "payment.failed":
        print(f"Not paid: {reference}. {event['message']}")

    elif name == "payment.refunded":
        print(f"Refunded: {reference}, {event['amount']}")

    elif name == "payout.confirmed":
        print(f"Payout arrived: {reference}")

    elif name == "payout.failed":
        print(f"Payout failed: {reference}. {event['message']}")

    else:
        print(f"Nothing to do for {name}: {reference}")

    return jsonify({"received": True})


if __name__ == "__main__":
    app.run(port=3000, debug=True)
