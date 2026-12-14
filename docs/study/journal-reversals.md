# Journal reversals

## What they do

A reversal is a separate journal entry that cancels the accounting effect of an original entry. The original remains available for review.

## FinCore example

A sale debits Cash 300 and credits Sales Revenue 300. Its reversal credits Cash 300 and debits Sales Revenue 300. Both entries balance individually, and together their postings net to zero for each affected account. The reversal has its own UUID and points to the original through `reverses_entry_id`.

## Trade-offs

FinCore allows one full reversal per original because a second reversal would apply the opposite effect twice. Reversing a reversal is also rejected. A corrected transaction can be posted as a new entry.

## Check your understanding

Which IDs and postings would you expect to see after reversing the original sale?

[Study guide index](README.md)
