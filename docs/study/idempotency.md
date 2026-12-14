# Payment idempotency

Suppose a ₹300 payment succeeds but the response times out. The caller cannot tell whether the payment went through. It retries with the same idempotency key that it sent on the original request.

The backend associates the key with the caller, operation, request details, and payment outcome. A retry with the same key and details returns the existing outcome or reports that the payment is still in progress. Reusing the key with different details is rejected. An intentional second payment uses a fresh key.

The transfer UUID identifies which payment record was created. The idempotency key identifies whether an incoming request is a retry. The backend must claim the key atomically so simultaneous requests cannot both start a payment. For external payments, reuse the provider's supported retry key or check the existing payment status before resubmitting an uncertain request.

[Study guide index](README.md)
