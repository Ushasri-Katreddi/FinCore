"""In-memory double-entry ledger for simulated funds."""

from dataclasses import dataclass, field
from typing import Literal
from uuid import UUID, uuid4


@dataclass(frozen=True)
class Account:
    account_id: str
    name: str

    def __post_init__(self) -> None:
        if not isinstance(self.account_id, str) or not self.account_id.strip():
            raise ValueError("Account ID must be a nonempty string")
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Account name must be a nonempty string")


@dataclass(frozen=True)
class Posting:
    account_id: str
    side: Literal["debit", "credit"]
    amount: int

    def __post_init__(self) -> None:
        if not isinstance(self.account_id, str) or not self.account_id.strip():
            raise ValueError("A posting requires an account ID")
        if self.side not in ("debit", "credit"):
            raise ValueError("Posting side must be debit or credit")
        if isinstance(self.amount, bool) or not isinstance(self.amount, int):
            raise TypeError("Posting amount must be an integer")
        if self.amount <= 0:
            raise ValueError("Posting amount must be positive")


@dataclass(frozen=True)
class JournalEntry:
    postings: tuple[Posting, ...]
    entry_id: UUID = field(default_factory=uuid4, kw_only=True)
    reverses_entry_id: UUID | None = None

    def __post_init__(self) -> None:
        if len(self.postings) < 2:
            raise ValueError("A journal entry requires at least two postings")
        debits = sum(p.amount for p in self.postings if p.side == "debit")
        credits = sum(p.amount for p in self.postings if p.side == "credit")
        if debits != credits:
            raise ValueError("Journal entry must balance")


class Ledger:
    def __init__(self) -> None:
        self._accounts: dict[str, Account] = {}
        self._entries: list[JournalEntry] = []

    def register_account(self, account: Account) -> None:
        if account.account_id in self._accounts:
            raise ValueError(f"Account already registered: {account.account_id}")
        self._accounts[account.account_id] = account

    @property
    def entries(self) -> tuple[JournalEntry, ...]:
        return tuple(self._entries)

    def post(self, *postings: Posting) -> JournalEntry:
        return self._post(postings)

    def reverse(self, entry_id: UUID) -> JournalEntry:
        """Post one full reversal of an original entry."""
        original = next(
            (entry for entry in self._entries if entry.entry_id == entry_id), None
        )
        if original is None:
            raise ValueError(f"Unknown journal entry: {entry_id}")
        if original.reverses_entry_id is not None:
            raise ValueError("Cannot reverse a reversal")
        if any(entry.reverses_entry_id == entry_id for entry in self._entries):
            raise ValueError(f"Journal entry already reversed: {entry_id}")

        postings = tuple(
            Posting(
                posting.account_id,
                "credit" if posting.side == "debit" else "debit",
                posting.amount,
            )
            for posting in original.postings
        )
        return self._post(postings, reverses_entry_id=original.entry_id)

    def _post(
        self, postings: tuple[Posting, ...], *, reverses_entry_id: UUID | None = None
    ) -> JournalEntry:
        if len(postings) < 2:
            raise ValueError("A journal entry requires at least two postings")

        for posting in postings:
            if posting.account_id not in self._accounts:
                raise ValueError(f"Unknown account: {posting.account_id}")

        entry = JournalEntry(postings, reverses_entry_id=reverses_entry_id)
        self._entries.append(entry)
        return entry
