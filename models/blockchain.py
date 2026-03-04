from __future__ import annotations

from datetime import datetime, timezone
from typing import Tuple

from models.block import Block
from models.transaction import Transaction
from services.storage_service import StorageService


class Blockchain:
    def __init__(
        self,
        storage: StorageService,
        block_size: int = 4,
        block_interval_seconds: int = 10,
    ) -> None:
        self.storage = storage
        self.block_size = block_size
        self.block_interval_seconds = block_interval_seconds
        self.transaction_pool: list[Transaction] = []
        self.chain: list[Block] = self.storage.load_chain()

        if not self.chain:
            self.create_genesis_block()

        self.last_block_created_at = datetime.now(timezone.utc)

    def create_genesis_block(self) -> Block:
        genesis = Block.create(index=0, previous_hash='0', transactions=[])
        self.chain.append(genesis)
        self.storage.save_block(genesis)
        return genesis

    def get_last_block(self) -> Block:
        return self.chain[-1]

    def add_transaction(self, tx: Transaction) -> Block | None:
        self.transaction_pool.append(tx)
        if len(self.transaction_pool) >= self.block_size:
            return self.create_block()
        return None

    def create_block(self) -> Block | None:
        if not self.transaction_pool:
            return None

        transactions = self.transaction_pool[: self.block_size]
        self.transaction_pool = self.transaction_pool[self.block_size :]

        previous = self.get_last_block()
        block = Block.create(
            index=previous.index + 1,
            previous_hash=previous.hash,
            transactions=transactions,
        )
        self.chain.append(block)
        self.storage.save_block(block)
        self.last_block_created_at = datetime.now(timezone.utc)
        return block

    def create_block_if_interval_elapsed(self) -> Block | None:
        if not self.transaction_pool:
            return None
        delta = datetime.now(timezone.utc) - self.last_block_created_at
        if delta.total_seconds() >= self.block_interval_seconds:
            return self.create_block()
        return None

    def validate_chain(self) -> Tuple[bool, str]:
        for i, block in enumerate(self.chain):
            recalculated = block.calculate_hash()
            if block.hash != recalculated:
                return False, f'Хеш блока #{block.index} не совпадает.'
            if i > 0 and block.previous_hash != self.chain[i - 1].hash:
                return False, f'Связь previous_hash нарушена в блоке #{block.index}.'
        return True, 'Цепочка корректна.'
