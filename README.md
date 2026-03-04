# Blockchain Desktop Simulator (Tkinter)

Desktop-приложение на Python, имитирующее hash-chain для страховых выплат.

## Что реализовано
- создание транзакций с хешем паспорта и имитацией подписи;
- пул транзакций;
- автоматическая сборка блока при `4` транзакциях;
- автоматическая сборка блока каждые `10` секунд (если пул не пустой);
- хранение блоков и транзакций в `SQLite` (`blockchain.db`);
- проверка целостности цепочки;
- имитация атаки (изменение транзакции в выбранном блоке с пересчетом только этого блока).

## Запуск
```bash
python3 app.py
```

## Структура
- `models/transaction.py` — модель транзакции.
- `models/block.py` — модель блока.
- `models/blockchain.py` — логика цепочки и валидации.
- `services/hash_service.py` — SHA256.
- `services/storage_service.py` — SQLite persistence.
- `services/attack_simulator.py` — симулятор взлома.
- `ui/main_window.py` — интерфейс Tkinter.
- `ui/block_view.py` — форматирование блока для UI.
