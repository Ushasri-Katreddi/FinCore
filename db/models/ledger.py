"""SQLAlchemy mappings for the ledger tables owned by the SQL migration."""

from sqlalchemy import BigInteger, Column, Integer, MetaData, Table, Text, Uuid

metadata = MetaData()

ledger_accounts = Table(
    "ledger_accounts",
    metadata,
    Column("tenant_id", Uuid, primary_key=True),
    Column("account_id", Uuid, primary_key=True),
    Column("account_code", Text, nullable=False),
    Column("name", Text, nullable=False),
)

journal_entries = Table(
    "journal_entries",
    metadata,
    Column("tenant_id", Uuid, primary_key=True),
    Column("entry_id", Uuid, primary_key=True),
    Column("reverses_entry_id", Uuid),
)

postings = Table(
    "postings",
    metadata,
    Column("tenant_id", Uuid, primary_key=True),
    Column("entry_id", Uuid, primary_key=True),
    Column("position", Integer, primary_key=True),
    Column("account_id", Uuid, nullable=False),
    Column("side", Text, nullable=False),
    Column("amount", BigInteger, nullable=False),
)
