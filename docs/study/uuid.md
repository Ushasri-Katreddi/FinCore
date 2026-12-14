# UUIDs

## What they are

UUID stands for Universally Unique Identifier. Python includes the `uuid` module in its standard library. Call `uuid4()` to generate a random UUID. `UUID` is the type of the resulting object.

## FinCore example

`Wallet.transfer_to()` calls `uuid4()` once. Wallet A's outgoing entry and wallet B's incoming entry store the same UUID as their transfer reference. That gives a caller a way to pair the entries, even if two transfers have identical amounts. The method returns that reference.

## Trade-offs

Each journal entry also has its own UUID. Two entries can contain identical postings and still represent separate events. A reversal receives its own ID and uses `reverses_entry_id` to reference the original entry's ID.

Random UUIDs let callers generate identifiers without coordinating through a shared counter. Collisions are extremely unlikely. A fresh UUID identifies a new operation. Handling retries requires a separate mechanism that recognizes a repeated request.

One million new FinCore transfers would generate one million UUIDs, or about 12 per second averaged over a day. Each transfer produces two wallet-history entries that share its UUID. Peak load and end-to-end performance would need their own measurements.

An external payment may have a merchant order ID, a payment provider's transaction ID, and a bank or network reference. Keep those IDs alongside FinCore's internal ID so reconciliation can link records across systems. The provider's API field defines how to interpret its identifier. [Paytm gateway docs](https://www.paytmpayments.com/docs/v1/payment-gateway) · [Google Pay for India API](https://developers.google.com/pay/india/api/merchant-sdk/reference/api)

UUIDv4 generation does not need a shared counter or a company to allocate IDs. Two banks can generate internal identifiers independently. When processing the same payment, they can link their local records using the reference carried by the payment rail. That reference follows the rail's rules and may use a different format from either bank's internal ID.

## What a leaked UUID reveals

A UUIDv4 has 122 random bits. The remaining bits identify its format. FinCore's UUIDs encode no amount, account, or timestamp. A leaked UUID can let someone correlate records where it appears. Access to the linked record depends on the backend checking the caller's permissions for that specific entry. FinCore's current ledger has no HTTP lookup endpoint. [RFC 9562](https://www.rfc-editor.org/rfc/rfc9562.html#section-5.4) · [OWASP object-level authorization](https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/)

## Check your understanding

What happens to the link between the two entries if each wallet calls `uuid4()` separately?

[Study guide index](README.md)
