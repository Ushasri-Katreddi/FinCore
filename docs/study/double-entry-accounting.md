# Double-entry accounting

An account groups records for a purpose such as cash or revenue. A posting is one amount recorded as a debit or credit to an account. A journal entry groups the postings for one event. An entry balances when total debits equal total credits.

FinCore registers ledger accounts by ID before posting. An entry can have equal debit and credit totals and still be rejected if one account ID is unknown. This catches errors such as typing `cahs` instead of `cash`.

## FinCore example

Suppose a simulated business receives 300 minor units in cash for a service. From the business's perspective, cash (an asset) increases with a debit of 300, and service revenue increases with a credit of 300. If the credit were 250, the entry would be out of balance. Rejecting it should leave the journal unchanged.

## How this relates to reconciliation

For a ₹300 cash sale paid with a ₹500 note, the shop gives back ₹200 and its cash drawer gains ₹300. A simple journal entry records Debit Cash ₹300 and Credit Sales Revenue ₹300. If the system needs to show the tender and change separately in the entry, it can record Debit Cash ₹500, Credit Cash ₹200, and Credit Sales Revenue ₹300. Total debits and credits are both ₹500, and the net increase in cash is ₹300. The result assumes those are the only cash changes in the example.

The ledger is the business's accounting record. If a shop receives 300 directly into its bank account for a sale, it can debit Bank 300 and credit Sales Revenue 300. The posting balances because both sides describe the same event. If the bank statement shows only 280 for that payment, reconciliation flags the difference of 20 for investigation. The journal entry still balances. An entry can also balance while being wrong, such as when both amounts are entered twice.

## Trade-offs

Separate, explicit debit and credit sides are readable when reviewing journals. A signed amount can represent both sides more compactly but requires a shared sign convention. For the first exercise, add positive amounts separately by side and compare the totals. Use integer minor units in a single currency.

## Check your understanding

If a business receives 300 in cash for a service, which two postings capture the event? What should the ledger do if only the debit is supplied?

[Study guide index](README.md)
