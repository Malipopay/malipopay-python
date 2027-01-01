# Changelog

## 1.2.0 (not released yet)

### Changed

- **A payment is now sent once.** Before, when Malipopay answered with an error or too late, the SDK sent the same payment up to two more times by itself. Each time could make another payment and put another prompt on the customer's phone. Now every call that creates, sends or changes something is sent once. Lists, searches and status checks are still repeated. This is true for `Malipopay` and `AsyncMalipopay`.
- `retries` no longer applies to payments; nothing to remove from your code. It sets how often a read is repeated, and nothing else. Our old examples showed it on clients that take payments, where every repeat could be a second payment.
- When a payment call gets no answer, the error now says that the payment may exist and that you should check its status by reference before trying again. The error is still a `ConnectionError`.
- **A payment waits 65 seconds for an answer, and a read 30.** Our server gives up after 60 seconds, so 30 was too short to hear what happened to a payment. A `timeout` you set yourself still applies to every call.

### Fixed

- **The invoice, customer and product types have the names the server reads**, such as `unit_price` instead of `unitPrice`. The server refuses or ignores the old names. `RecordPaymentParams` takes `invoice_no` or `invoice_id`. `PaymentMethodDetails.type` is the exact method, such as `MPESA_TZ_PUSH`, and `pay_now` needs the `customer` who pays.
- **Webhooks: the event's name is in `event`, and every field is at the top level.** The guide described a message that Malipopay never sent, with the details in `data` and names such as `payment.completed`. Code written from that guide never saw a payment. Read `event["event"]`, `event["reference"]`, `event["amount"]` and `event["status"]`. The names are `payment.confirmed`, `payment.failed`, `payment.refunded`, `payout.approved`, `payout.confirmed`, `payout.failed` and a few more in the [guide](docs/webhooks.md#event-types). An event this version does not know is handed to you too. The signature check has not changed.
- **The SMS calls work.** They went to an address the server does not have, so every one of them failed.
- **Date filters work.** The server ignored the names we sent, so a list for one month held every month, and totals made from it were wrong. The SDK now sends `dateFrom` and `dateTo`. You can still write `from` and `to`, or `from_date` and `to_date`.
- **`page` works.** The server starts a list at a row number and does not look at `page`, so page 2 was page 1 again. The SDK now works out the row.
- `payments.report` accepts `from_date` and `to_date`, as its type said.
- `transactions.tariffs` takes the amount, provider, category and network that the server asks for. Without them it always failed.

### Removed from the types

- `query` on `PaymentSearchParams`, and `type` and `status` on `TransactionSearchParams`. The server never read them. Search payments by `reference`, `customerReference`, `phone` or `fullName`, and use `transactions.paginate` to filter transactions.

### Not working yet

- `account.search_transactions` and `account.search_reconciliation`. For one payment, use `account.get_reconciliation`.

### Guides

- **Invoices: the guides and examples now use the names the server reads.** They said `unitPrice`, `dueDate`, `taxRate`, a customer id and `invoiceId`. The server does not read those, so it refuses an invoice made from the old guide. Use `unit_price`, `tax_code`, `due_date` and a `customer` with a phone number, and `invoice_no` to record a payment. Look for the old names in your code.
- **Calls that an API key cannot make yet are marked.** Sending money out, approvals, lists of customers and transactions, and a few more need a dashboard sign-in. The server answers a key with an error. They are listed in the [README](README.md#calls-that-need-a-dashboard-sign-in) and in each call's own comment.
- Fields that the server does not read are gone from the payment examples, such as `provider`, `currency` and `callbackUrl`. The network comes from the phone number, and the webhook address from your dashboard.
- **Check the status and the amount before you hand over anything.** `payment.confirmed` also comes when only part of the amount has arrived. Every example now does both checks, and compares with the price in your own records. Look for this in your code.
- The webhook guide says which header carries which signature while you change the webhook secret.
- **The payment statuses are the real ones.** A paid payment is `SUCCESSFUL` or `PAID`. The guides said `COMPLETED`, which no payment ever has, so a check for it never saw a paid payment. Look for it in your code.
- The advice to use more retries for payments, and the examples that collected in a loop, are gone. They are replaced by how to look a payment up first.

## 1.1.0

- The brand is spelled Malipopay everywhere.

## 1.0.0

- First release.
