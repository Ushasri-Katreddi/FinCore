import unittest
from dataclasses import FrozenInstanceError

from wallet import InsufficientFundsError, Movement, Wallet


class WalletCreationTests(unittest.TestCase):
    def test_valid_opening_balances(self) -> None:
        for opening_balance in (0, 1000):
            with self.subTest(opening_balance=opening_balance):
                wallet = Wallet(opening_balance)
                self.assertEqual(wallet.balance, opening_balance)
                self.assertEqual(wallet.history, ())

    def test_negative_opening_balance(self) -> None:
        with self.assertRaises(ValueError):
            Wallet(-1)

    def test_non_integer_opening_balances(self) -> None:
        for opening_balance in (1.5, "1000", True, False):
            with self.subTest(opening_balance=opening_balance):
                with self.assertRaises(TypeError):
                    Wallet(opening_balance)

    def test_public_balance_and_history_are_read_only(self) -> None:
        wallet = Wallet(1000)
        with self.assertRaises(AttributeError):
            setattr(wallet, "balance", 0)
        with self.assertRaises(AttributeError):
            setattr(wallet, "history", ())


class WalletMovementTests(unittest.TestCase):
    def test_deposit_then_withdraw_exact_balance(self) -> None:
        wallet = Wallet(1000)
        wallet.deposit(250)
        self.assertEqual(wallet.balance, 1250)
        wallet.withdraw(1250)
        self.assertEqual(wallet.balance, 0)
        self.assertEqual(
            wallet.history, (Movement("deposit", 250), Movement("withdrawal", 1250))
        )

    def test_invalid_amounts_preserve_balance_and_history(self) -> None:
        wallet = Wallet(1000)
        wallet.deposit(100)
        before = wallet.balance, wallet.history
        cases = (
            (0, ValueError),
            (-1, ValueError),
            (1.5, TypeError),
            ("100", TypeError),
            (True, TypeError),
        )
        for operation in (wallet.deposit, wallet.withdraw):
            for amount, error in cases:
                with self.subTest(operation=operation.__name__, amount=amount):
                    with self.assertRaises(error):
                        operation(amount)
                    self.assertEqual((wallet.balance, wallet.history), before)

    def test_insufficient_funds_preserves_balance_and_history(self) -> None:
        wallet = Wallet(1000)
        wallet.withdraw(100)
        before = wallet.balance, wallet.history
        with self.assertRaises(InsufficientFundsError):
            wallet.withdraw(901)
        self.assertEqual((wallet.balance, wallet.history), before)

    def test_history_records_are_immutable_snapshots(self) -> None:
        wallet = Wallet(0)
        other_wallet = Wallet(0)
        wallet.deposit(100)
        snapshot = wallet.history
        with self.assertRaises(FrozenInstanceError):
            setattr(snapshot[0], "amount", 999)
        wallet.withdraw(25)
        self.assertEqual(snapshot, (Movement("deposit", 100),))
        self.assertEqual(len(wallet.history), 2)
        self.assertEqual(other_wallet.history, ())


class WalletTransferTests(unittest.TestCase):
    def test_transfer_preserves_total_and_links_history(self) -> None:
        source, destination = Wallet(1000), Wallet(250)
        source.deposit(100)
        destination.withdraw(50)
        total = source.balance + destination.balance
        reference = source.transfer_to(destination, 300)

        self.assertEqual((source.balance, destination.balance), (800, 500))
        self.assertEqual(source.balance + destination.balance, total)
        self.assertEqual(
            source.history,
            (Movement("deposit", 100), Movement("transfer_out", 300, reference)),
        )
        self.assertEqual(
            destination.history,
            (Movement("withdrawal", 50), Movement("transfer_in", 300, reference)),
        )
        self.assertNotEqual(source.transfer_to(destination, 1), reference)

    def test_transfer_exact_balance(self) -> None:
        source, destination = Wallet(1000), Wallet(250)
        source.transfer_to(destination, 1000)
        self.assertEqual((source.balance, destination.balance), (0, 1250))

    def test_rejected_transfers_preserve_both_wallets(self) -> None:
        source, destination = Wallet(1000), Wallet(250)
        source.deposit(100)
        destination.deposit(50)
        before = (source.balance, source.history), (destination.balance, destination.history)
        cases = (
            (destination, 1101, InsufficientFundsError),
            (destination, 0, ValueError),
            (destination, -1, ValueError),
            (destination, 1.5, TypeError),
            (destination, "100", TypeError),
            (destination, True, TypeError),
            (source, 100, ValueError),
            (None, 100, TypeError),
        )
        for target, amount, error in cases:
            with self.subTest(target=target, amount=amount):
                with self.assertRaises(error):
                    source.transfer_to(target, amount)
                self.assertEqual(
                    ((source.balance, source.history), (destination.balance, destination.history)),
                    before,
                )

    def test_failed_destination_append_rolls_back_source_history(self) -> None:
        class FailingHistory(list[Movement]):
            def append(self, movement: Movement) -> None:
                raise MemoryError("Unable to append movement")

        source, destination = Wallet(1000), Wallet(250)
        source.deposit(100)
        destination.deposit(50)
        destination._history = FailingHistory(destination.history)
        with self.assertRaises(MemoryError):
            source.transfer_to(destination, 300)
        self.assertEqual((source.balance, destination.balance), (1100, 300))
        self.assertEqual(source.history, (Movement("deposit", 100),))
        self.assertEqual(destination.history, (Movement("deposit", 50),))
