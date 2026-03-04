from models.blockchain import Blockchain


class AttackSimulator:
    def __init__(self, blockchain: Blockchain) -> None:
        self.blockchain = blockchain

    def tamper_transaction(self, block_index: int, tx_position: int, new_insurance_amount: float) -> str:
        if block_index <= 0 or block_index >= len(self.blockchain.chain):
            return 'Нельзя изменять genesis или несуществующий блок.'

        block = self.blockchain.chain[block_index]
        if tx_position < 0 or tx_position >= len(block.transactions):
            return 'Некорректный индекс транзакции.'

        tx = block.transactions[tx_position]
        tx.insurance_amount = new_insurance_amount
        tx.payout_amount = round(new_insurance_amount * tx.payout_percent / 100.0, 2)

        self.blockchain.storage.update_transaction_amount(
            block_index=block.index,
            transaction_id=tx.transaction_id,
            insurance_amount=tx.insurance_amount,
            payout_amount=tx.payout_amount,
        )

        block.hash = block.calculate_hash()
        self.blockchain.storage.update_block_hash(block.index, block.hash)

        return (
            f'Транзакция {tx.transaction_id[:8]}... в блоке #{block.index} изменена. '
            'Хеш блока пересчитан, последующие блоки не обновлялись.'
        )
