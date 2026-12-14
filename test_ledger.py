import unittest
from dataclasses import FrozenInstanceError
from uuid import UUID, uuid4

from ledger import Account, Ledger, Posting


class LedgerAccountTests(unittest.TestCase):
    def setUp(self) -> None:
        self.ledger = Ledger()
        self.ledger.register_account(Account("cash", "Cash"))
        self.ledger.register_account(Account("revenue", "Service Revenue"))

    def test_rejects_blank_account_id_or_name(self) -> None:
        with self.assertRaisesRegex(ValueError, "Account ID"):
            Account(" ", "Cash")
        with self.assertRaisesRegex(ValueError, "Account name"):
            Account("cash", "")

    def test_rejects_duplicate_account_id(self) -> None:
        with self.assertRaisesRegex(ValueError, "Account already registered: cash"):
            self.ledger.register_account(Account("cash", "Another Cash Account"))

    def test_posts_to_registered_accounts(self) -> None:
        postings = (Posting("cash", "debit", 300), Posting("revenue", "credit", 300))
        entry = self.ledger.post(*postings)
        self.assertEqual(entry.postings, postings)
        self.assertEqual(self.ledger.entries, (entry,))

    def test_identical_postings_receive_distinct_entry_ids(self) -> None:
        postings = (Posting("cash", "debit", 300), Posting("revenue", "credit", 300))
        first = self.ledger.post(*postings)
        second = self.ledger.post(*postings)

        self.assertIsInstance(first.entry_id, UUID)
        self.assertIsInstance(second.entry_id, UUID)
        self.assertNotEqual(first.entry_id, second.entry_id)
        self.assertEqual(
            tuple(entry.entry_id for entry in self.ledger.entries),
            (first.entry_id, second.entry_id),
        )

    def test_rejected_postings_leave_existing_journal_unchanged(self) -> None:
        cash = Posting("cash", "debit", 300)
        self.ledger.post(cash, Posting("revenue", "credit", 300))
        before = self.ledger.entries

        with self.assertRaisesRegex(ValueError, "Unknown account: typo"):
            self.ledger.post(cash, Posting("typo", "credit", 300))
        self.assertEqual(self.ledger.entries, before)

        with self.assertRaisesRegex(ValueError, "Journal entry must balance"):
            self.ledger.post(cash, Posting("revenue", "credit", 250))
        self.assertEqual(self.ledger.entries, before)


class LedgerReversalTests(unittest.TestCase):
    def setUp(self) -> None:
        self.ledger = Ledger()
        self.ledger.register_account(Account("cash", "Cash"))
        self.ledger.register_account(Account("revenue", "Service Revenue"))
        self.postings = (
            Posting("cash", "debit", 500),
            Posting("cash", "credit", 200),
            Posting("revenue", "credit", 300),
        )
        self.original = self.ledger.post(*self.postings)

    def test_reversal_offsets_and_links_original(self) -> None:
        reversal = self.ledger.reverse(self.original.entry_id)

        self.assertNotEqual(reversal.entry_id, self.original.entry_id)
        self.assertEqual(reversal.reverses_entry_id, self.original.entry_id)
        self.assertEqual(
            reversal.postings,
            (
                Posting("cash", "credit", 500),
                Posting("cash", "debit", 200),
                Posting("revenue", "debit", 300),
            ),
        )
        self.assertEqual(self.original.postings, self.postings)
        self.assertIsNone(self.original.reverses_entry_id)
        self.assertEqual(self.ledger.entries, (self.original, reversal))
        with self.assertRaises(FrozenInstanceError):
            setattr(reversal, "reverses_entry_id", None)
        with self.assertRaises(FrozenInstanceError):
            setattr(reversal.postings[0], "amount", 1)

    def test_unknown_entry_leaves_journal_unchanged(self) -> None:
        before = self.ledger.entries
        with self.assertRaisesRegex(ValueError, "Unknown journal entry"):
            self.ledger.reverse(uuid4())
        self.assertEqual(self.ledger.entries, before)

    def test_duplicate_reversal_leaves_journal_unchanged(self) -> None:
        self.ledger.reverse(self.original.entry_id)
        before = self.ledger.entries
        with self.assertRaisesRegex(ValueError, "already reversed"):
            self.ledger.reverse(self.original.entry_id)
        self.assertEqual(self.ledger.entries, before)

    def test_reversing_a_reversal_leaves_journal_unchanged(self) -> None:
        reversal = self.ledger.reverse(self.original.entry_id)
        before = self.ledger.entries
        with self.assertRaisesRegex(ValueError, "Cannot reverse a reversal"):
            self.ledger.reverse(reversal.entry_id)
        self.assertEqual(self.ledger.entries, before)
