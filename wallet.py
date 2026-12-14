"""In-memory wallet for simulated funds."""

from dataclasses import dataclass
from typing import Literal
from uuid import UUID, uuid4


class InsufficientFundsError(ValueError):
    """The wallet cannot cover the requested movement."""


@dataclass(frozen=True)
class Movement:
    """One successful change to a wallet balance."""

    operation: Literal["deposit", "withdrawal", "transfer_out", "transfer_in"]
    amount: int
    transfer_reference: UUID | None = None


class Wallet:
    """A wallet whose balance is expressed in integer minor units."""

    def __init__(self, opening_balance: int) -> None:
        if isinstance(opening_balance, bool) or not isinstance(opening_balance, int):
            raise TypeError("Opening balance must be an integer in minor units")
        if opening_balance < 0:
            raise ValueError("Opening balance cannot be negative")

        self._balance = opening_balance
        self._history: list[Movement] = []

    @property
    def balance(self) -> int:
        return self._balance

    @property
    def history(self) -> tuple[Movement, ...]:
        """Return an immutable snapshot of successful movements."""
        return tuple(self._history)

    def deposit(self, amount: int) -> None:
        self._validate_amount(amount)
        new_balance = self._balance + amount
        self._history.append(Movement("deposit", amount))
        self._balance = new_balance

    def withdraw(self, amount: int) -> None:
        self._validate_amount(amount)
        if amount > self._balance:
            raise InsufficientFundsError("Withdrawal exceeds the wallet balance")
        new_balance = self._balance - amount
        self._history.append(Movement("withdrawal", amount))
        self._balance = new_balance

    @staticmethod
    def _validate_amount(amount: int) -> None:
        if isinstance(amount, bool) or not isinstance(amount, int):
            raise TypeError("Amount must be an integer in minor units")
        if amount <= 0:
            raise ValueError("Amount must be positive")

    def transfer_to(self, destination: "Wallet", amount: int) -> UUID:
        """Move funds between two wallets and return the shared reference."""
        if not isinstance(destination, Wallet):
            raise TypeError("Destination must be a wallet")
        if destination is self:
            raise ValueError("Cannot transfer to the same wallet")
        self._validate_amount(amount)
        if amount > self._balance:
            raise InsufficientFundsError("Transfer exceeds the wallet balance")

        source_balance = self._balance - amount
        destination_balance = destination._balance + amount
        reference = uuid4()
        outgoing = Movement("transfer_out", amount, reference)
        incoming = Movement("transfer_in", amount, reference)

        self._history.append(outgoing)
        try:
            destination._history.append(incoming)
        except Exception:
            self._history.pop()
            raise
        self._balance = source_balance
        destination._balance = destination_balance
        return reference
