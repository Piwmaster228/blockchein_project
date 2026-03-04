import sqlite3
from pathlib import Path
from typing import Iterable

from models.block import Block
from models.transaction import Transaction


class StorageService:
    def __init__(self, db_path: str = 'blockchain.db') -> None:
        self.db_path = Path(db_path)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                '''
                CREATE TABLE IF NOT EXISTS blocks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    block_index INTEGER UNIQUE NOT NULL,
                    previous_hash TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    nonce INTEGER NOT NULL,
                    hash TEXT NOT NULL
                )
                '''
            )
            conn.execute(
                '''
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    block_index INTEGER NOT NULL,
                    transaction_id TEXT NOT NULL,
                    contract_number TEXT NOT NULL,
                    sender TEXT NOT NULL,
                    receiver TEXT NOT NULL,
                    passport_hash TEXT NOT NULL,
                    insurance_amount REAL NOT NULL,
                    payout_percent REAL NOT NULL,
                    payout_amount REAL NOT NULL,
                    timestamp TEXT NOT NULL,
                    signature TEXT NOT NULL,
                    FOREIGN KEY(block_index) REFERENCES blocks(block_index)
                )
                '''
            )

    def save_block(self, block: Block) -> None:
        with self._connect() as conn:
            conn.execute(
                '''
                INSERT INTO blocks(block_index, previous_hash, timestamp, nonce, hash)
                VALUES(?, ?, ?, ?, ?)
                ''',
                (block.index, block.previous_hash, block.timestamp, block.nonce, block.hash),
            )
            conn.executemany(
                '''
                INSERT INTO transactions(
                    block_index, transaction_id, contract_number, sender, receiver,
                    passport_hash, insurance_amount, payout_percent, payout_amount,
                    timestamp, signature
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''',
                [
                    (
                        block.index,
                        tx.transaction_id,
                        tx.contract_number,
                        tx.sender,
                        tx.receiver,
                        tx.passport_hash,
                        tx.insurance_amount,
                        tx.payout_percent,
                        tx.payout_amount,
                        tx.timestamp,
                        tx.signature,
                    )
                    for tx in block.transactions
                ],
            )

    def load_chain(self) -> list[Block]:
        with self._connect() as conn:
            block_rows = conn.execute('SELECT * FROM blocks ORDER BY block_index').fetchall()
            if not block_rows:
                return []
            tx_rows = conn.execute('SELECT * FROM transactions ORDER BY block_index, id').fetchall()

        tx_map: dict[int, list[Transaction]] = {}
        for row in tx_rows:
            tx = Transaction(
                transaction_id=row['transaction_id'],
                contract_number=row['contract_number'],
                sender=row['sender'],
                receiver=row['receiver'],
                passport_hash=row['passport_hash'],
                insurance_amount=row['insurance_amount'],
                payout_percent=row['payout_percent'],
                payout_amount=row['payout_amount'],
                timestamp=row['timestamp'],
                signature=row['signature'],
            )
            tx_map.setdefault(row['block_index'], []).append(tx)

        chain: list[Block] = []
        for row in block_rows:
            chain.append(
                Block(
                    index=row['block_index'],
                    previous_hash=row['previous_hash'],
                    timestamp=row['timestamp'],
                    transactions=tx_map.get(row['block_index'], []),
                    nonce=row['nonce'],
                    hash=row['hash'],
                )
            )
        return chain

    def update_block_hash(self, block_index: int, new_hash: str) -> None:
        with self._connect() as conn:
            conn.execute('UPDATE blocks SET hash = ? WHERE block_index = ?', (new_hash, block_index))

    def update_transaction_amount(self, block_index: int, transaction_id: str, insurance_amount: float, payout_amount: float) -> bool:
        with self._connect() as conn:
            cur = conn.execute(
                '''
                UPDATE transactions
                SET insurance_amount = ?, payout_amount = ?
                WHERE block_index = ? AND transaction_id = ?
                ''',
                (insurance_amount, payout_amount, block_index, transaction_id),
            )
            return cur.rowcount > 0
