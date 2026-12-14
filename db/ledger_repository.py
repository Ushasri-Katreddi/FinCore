"""Persist validated ledger entries using a caller-owned transaction."""

from uuid import UUID

from sqlalchemy import insert, select
from sqlalchemy.orm import Session

from db.models.ledger import journal_entries, ledger_accounts, postings
from ledger import Account, JournalEntry, Posting


class LedgerRepository:
    def __init__(self, session: Session, tenant_id: UUID) -> None:
        self._session = session
        self._tenant_id = tenant_id

    def add_account(self, account_id: UUID, account: Account) -> None:
        self._session.execute(
            insert(ledger_accounts),
            {
                "tenant_id": self._tenant_id,
                "account_id": account_id,
                "account_code": account.account_id,
                "name": account.name,
            },
        )

    def save(self, entry: JournalEntry) -> None:
        rows = [
            {
                "tenant_id": self._tenant_id,
                "entry_id": entry.entry_id,
                "position": position,
                "account_id": UUID(posting.account_id),
                "side": posting.side,
                "amount": posting.amount,
            }
            for position, posting in enumerate(entry.postings)
        ]
        self._session.execute(
            insert(journal_entries),
            {
                "tenant_id": self._tenant_id,
                "entry_id": entry.entry_id,
                "reverses_entry_id": entry.reverses_entry_id,
            },
        )
        self._session.execute(insert(postings), rows)

    def get(self, entry_id: UUID) -> JournalEntry | None:
        statement = (
            select(
                journal_entries.c.reverses_entry_id,
                postings.c.account_id,
                postings.c.side,
                postings.c.amount,
            )
            .select_from(
                journal_entries.join(
                    postings,
                    (journal_entries.c.tenant_id == postings.c.tenant_id)
                    & (journal_entries.c.entry_id == postings.c.entry_id),
                )
            )
            .where(
                journal_entries.c.tenant_id == self._tenant_id,
                journal_entries.c.entry_id == entry_id,
            )
            .order_by(postings.c.position)
        )
        rows = self._session.execute(statement).all()
        if not rows:
            return None
        return JournalEntry(
            tuple(Posting(str(row.account_id), row.side, row.amount) for row in rows),
            entry_id=entry_id,
            reverses_entry_id=rows[0].reverses_entry_id,
        )
