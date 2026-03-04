from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import List

from models.transaction import Transaction
from services.hash_service import sha256_json


@dataclass
class Block:
    index: int
    previous_hash: str
    timestamp: str
    transactions: List[Transaction] = field(default_factory=list)
    nonce: int = 0
    hash: str = ''

    @classmethod
    def create(cls, index: int, previous_hash: str, transactions: List[Transaction], nonce: int = 0) -> 'Block':
        block = cls(
            index=index,
            previous_hash=previous_hash,
            timestamp=datetime.now(timezone.utc).isoformat(),
            transactions=transactions,
            nonce=nonce,
        )
        block.hash = block.calculate_hash()
        return block

    def calculate_hash(self) -> str:
        payload = {
            'index': self.index,
            'previous_hash': self.previous_hash,
            'timestamp': self.timestamp,
            'transactions': [tx.to_dict() for tx in self.transactions],
            'nonce': self.nonce,
        }
        return sha256_json(payload)

    def to_dict(self) -> dict:
        return {
            'index': self.index,
            'previous_hash': self.previous_hash,
            'timestamp': self.timestamp,
            'transactions': [tx.to_dict() for tx in self.transactions],
            'nonce': self.nonce,
            'hash': self.hash,
        }
