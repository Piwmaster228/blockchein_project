from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from uuid import uuid4

from services.hash_service import sha256_text


@dataclass
class Transaction:
    transaction_id: str
    contract_number: str
    sender: str
    receiver: str
    passport_hash: str
    insurance_amount: float
    payout_percent: float
    payout_amount: float
    timestamp: str
    signature: str

    @classmethod
    def create(
        cls,
        contract_number: str,
        sender: str,
        receiver: str,
        passport_plain: str,
        insurance_amount: float,
        payout_percent: float,
    ) -> 'Transaction':
        payout_amount = round(insurance_amount * payout_percent / 100.0, 2)
        timestamp = datetime.now(timezone.utc).isoformat()
        tx_id = str(uuid4())
        passport_hash = sha256_text(passport_plain)
        signature_seed = f'{tx_id}|{sender}|{receiver}|{timestamp}'
        signature = sha256_text(signature_seed)
        return cls(
            transaction_id=tx_id,
            contract_number=contract_number,
            sender=sender,
            receiver=receiver,
            passport_hash=passport_hash,
            insurance_amount=insurance_amount,
            payout_percent=payout_percent,
            payout_amount=payout_amount,
            timestamp=timestamp,
            signature=signature,
        )

    def to_dict(self) -> dict:
        return asdict(self)
