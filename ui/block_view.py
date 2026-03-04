from models.block import Block


def format_block(block: Block) -> str:
    tx_lines = []
    for i, tx in enumerate(block.transactions, start=1):
        tx_lines.append(
            f"  - TX{i}: {tx.transaction_id[:8]}... | contract={tx.contract_number} | "
            f"amount={tx.insurance_amount} | payout={tx.payout_amount}"
        )
    tx_body = '\n'.join(tx_lines) if tx_lines else '  - нет транзакций'
    return (
        f'Block #{block.index}\n'
        f'Hash: {block.hash}\n'
        f'Prev: {block.previous_hash}\n'
        f'Timestamp: {block.timestamp}\n'
        f'Transactions:\n{tx_body}\n'
    )
