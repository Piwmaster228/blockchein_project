from models.blockchain import Blockchain
from services.storage_service import StorageService
from ui.main_window import MainWindow


def main() -> None:
    storage = StorageService('blockchain.db')
    blockchain = Blockchain(storage=storage, block_size=4, block_interval_seconds=10)
    app = MainWindow(blockchain)
    app.mainloop()


if __name__ == '__main__':
    main()
