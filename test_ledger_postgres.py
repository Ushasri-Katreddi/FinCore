"""Opt-in integration tests for a migrated local fincore_test database."""

import os
import unittest
from uuid import uuid4

from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import DBAPIError, IntegrityError
from sqlalchemy.pool import NullPool

from db.ledger_repository import LedgerRepository
from db.session import create_database_engine, tenant_transaction
from ledger import Account, JournalEntry, Ledger, Posting


class PostgreSQLLedgerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        admin_url = os.getenv("FINCORE_TEST_ADMIN_URL")
        app_url = os.getenv("FINCORE_DATABASE_URL")
        if not admin_url or not app_url:
            raise unittest.SkipTest("Set both FinCore database URLs to run PostgreSQL tests")

        admin = make_url(admin_url)
        app = make_url(app_url)
        for url in (admin, app):
            if (
                url.drivername not in {"postgresql", "postgresql+psycopg"}
                or url.database != "fincore_test"
                or url.host not in {"localhost", "127.0.0.1", "::1"}
                or url.query
            ):
                raise ValueError("Integration tests require plain local fincore_test URLs")
        if app.username != "fincore_app":
            raise ValueError("Integration tests require the fincore_app role")
        if (admin.host, admin.port or 5432) != (app.host, app.port or 5432):
            raise ValueError("Both test URLs must point to the same local PostgreSQL server")

        cls.admin = create_engine(admin.set(drivername="postgresql+psycopg"))
        cls.addClassCleanup(cls.admin.dispose)
        cls.app = create_database_engine()
        cls.addClassCleanup(cls.app.dispose)
        cls.reader = create_engine(
            app.set(drivername="postgresql+psycopg"), poolclass=NullPool
        )
        cls.addClassCleanup(cls.reader.dispose)
        with cls.app.connect() as connection:
            role = connection.execute(text("""
                SELECT rolname, rolsuper, rolbypassrls
                FROM pg_roles WHERE rolname = current_user
            """)).one()
            if tuple(role) != ("fincore_app", False, False):
                raise RuntimeError("Expected fincore_app with row security enforced")

    def setUp(self) -> None:
        self.tenant_a, self.tenant_b = uuid4(), uuid4()
        self.cash, self.revenue = uuid4(), uuid4()
        self.tenant_params = {"a": self.tenant_a, "b": self.tenant_b}
        with self.admin.begin() as connection:
            connection.execute(
                text("INSERT INTO public.tenants (tenant_id) VALUES (:a), (:b)"),
                self.tenant_params,
            )
        self.addCleanup(self._cleanup_test_rows)
        with tenant_transaction(self.app, self.tenant_a) as session:
            repository = LedgerRepository(session, self.tenant_a)
            repository.add_account(self.cash, Account("cash", "Cash"))
            repository.add_account(self.revenue, Account("revenue", "Sales Revenue"))

    def _cleanup_test_rows(self) -> None:
        with self.admin.begin() as connection:
            for table in ("postings", "journal_entries", "ledger_accounts", "tenants"):
                connection.execute(
                    text(f"DELETE FROM public.{table} WHERE tenant_id IN (:a, :b)"),
                    self.tenant_params,
                )

    def _sale(self) -> tuple[Ledger, JournalEntry]:
        ledger = Ledger()
        ledger.register_account(Account(str(self.cash), "Cash"))
        ledger.register_account(Account(str(self.revenue), "Sales Revenue"))
        entry = ledger.post(
            Posting(str(self.cash), "debit", 30000),
            Posting(str(self.revenue), "credit", 30000),
        )
        return ledger, entry

    def test_sale_and_reversal_survive_reconnection(self) -> None:
        ledger, entry = self._sale()
        with tenant_transaction(self.app, self.tenant_a) as session:
            LedgerRepository(session, self.tenant_a).save(entry)
        reversal = ledger.reverse(entry.entry_id)
        with tenant_transaction(self.reader, self.tenant_a) as session:
            repository = LedgerRepository(session, self.tenant_a)
            self.assertEqual(repository.get(entry.entry_id), entry)
            repository.save(reversal)
        with tenant_transaction(self.reader, self.tenant_a) as session:
            repository = LedgerRepository(session, self.tenant_a)
            self.assertEqual(repository.get(entry.entry_id), entry)
            self.assertEqual(repository.get(reversal.entry_id), reversal)

    def test_cross_tenant_account_rejection_rolls_back_header_and_postings(self) -> None:
        _, entry = self._sale()
        with self.assertRaises(IntegrityError) as error:
            with tenant_transaction(self.app, self.tenant_b) as session:
                LedgerRepository(session, self.tenant_b).save(entry)
        self.assertEqual(error.exception.orig.sqlstate, "23503")
        params = {"tenant": self.tenant_b, "entry": entry.entry_id}
        with self.admin.connect() as connection:
            for table in ("journal_entries", "postings"):
                count = connection.scalar(
                    text(f"SELECT count(*) FROM public.{table} "
                         "WHERE tenant_id = :tenant AND entry_id = :entry"),
                    params,
                )
                self.assertEqual(count, 0)

    def test_rls_hides_and_rejects_other_tenant_rows(self) -> None:
        _, entry = self._sale()
        with tenant_transaction(self.app, self.tenant_a) as session:
            LedgerRepository(session, self.tenant_a).save(entry)
        with tenant_transaction(self.app, self.tenant_b) as session:
            count = session.scalar(
                text("SELECT count(*) FROM public.journal_entries WHERE entry_id = :id"),
                {"id": entry.entry_id},
            )
            self.assertEqual(count, 0)
        with self.assertRaises(DBAPIError) as error:
            with tenant_transaction(self.app, self.tenant_b) as session:
                LedgerRepository(session, self.tenant_a).save(self._sale()[1])
        self.assertEqual(error.exception.orig.sqlstate, "42501")

    def test_app_cannot_update_or_delete_posted_records(self) -> None:
        _, entry = self._sale()
        with tenant_transaction(self.app, self.tenant_a) as session:
            LedgerRepository(session, self.tenant_a).save(entry)
        for statement in (
            "UPDATE public.journal_entries SET reverses_entry_id = NULL WHERE entry_id = :id",
            "DELETE FROM public.journal_entries WHERE entry_id = :id",
            "UPDATE public.postings SET amount = 1 WHERE entry_id = :id",
            "DELETE FROM public.postings WHERE entry_id = :id",
        ):
            with self.subTest(statement=statement), self.assertRaises(DBAPIError) as error:
                with tenant_transaction(self.app, self.tenant_a) as session:
                    session.execute(text(statement), {"id": entry.entry_id})
            self.assertEqual(error.exception.orig.sqlstate, "42501")
