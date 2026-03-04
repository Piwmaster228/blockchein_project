from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from models.blockchain import Blockchain
from models.transaction import Transaction
from services.attack_simulator import AttackSimulator
from ui.block_view import format_block


class MainWindow(tk.Tk):
    def __init__(self, blockchain: Blockchain):
        super().__init__()
        self.title('Hash-Chain Insurance Simulator')
        self.geometry('1000x700')

        self.blockchain = blockchain
        self.attack = AttackSimulator(blockchain)

        self._build_layout()
        self.refresh_blocks()
        self._start_interval_block_timer()

    def _build_layout(self) -> None:
        root = ttk.Frame(self, padding=12)
        root.pack(fill=tk.BOTH, expand=True)

        form = ttk.LabelFrame(root, text='Создание транзакции', padding=10)
        form.pack(fill=tk.X)

        self.contract_var = tk.StringVar()
        self.sender_var = tk.StringVar()
        self.receiver_var = tk.StringVar()
        self.passport_var = tk.StringVar()
        self.insurance_var = tk.StringVar()
        self.percent_var = tk.StringVar(value='20')

        fields = [
            ('Номер договора', self.contract_var),
            ('Отправитель (ID)', self.sender_var),
            ('Получатель (ID)', self.receiver_var),
            ('Паспорт', self.passport_var),
            ('Страховая сумма', self.insurance_var),
            ('Процент выплаты', self.percent_var),
        ]
        for i, (label, var) in enumerate(fields):
            ttk.Label(form, text=label).grid(row=i // 2, column=(i % 2) * 2, sticky='w', padx=5, pady=5)
            ttk.Entry(form, textvariable=var, width=30).grid(row=i // 2, column=(i % 2) * 2 + 1, sticky='ew', padx=5, pady=5)

        form.columnconfigure(1, weight=1)
        form.columnconfigure(3, weight=1)

        actions = ttk.Frame(root)
        actions.pack(fill=tk.X, pady=8)

        ttk.Button(actions, text='Создать транзакцию', command=self.create_transaction).pack(side=tk.LEFT, padx=4)
        ttk.Button(actions, text='Проверить цепочку', command=self.validate_chain).pack(side=tk.LEFT, padx=4)
        ttk.Button(actions, text='Принудительно создать блок', command=self.force_create_block).pack(side=tk.LEFT, padx=4)

        attack_frame = ttk.LabelFrame(root, text='Имитация атаки', padding=10)
        attack_frame.pack(fill=tk.X, pady=8)

        self.attack_block_var = tk.StringVar(value='2')
        self.attack_tx_var = tk.StringVar(value='0')
        self.attack_amount_var = tk.StringVar(value='999999')

        ttk.Label(attack_frame, text='Блок №').grid(row=0, column=0, padx=5, pady=5)
        ttk.Entry(attack_frame, textvariable=self.attack_block_var, width=10).grid(row=0, column=1, padx=5)
        ttk.Label(attack_frame, text='Индекс TX').grid(row=0, column=2, padx=5)
        ttk.Entry(attack_frame, textvariable=self.attack_tx_var, width=10).grid(row=0, column=3, padx=5)
        ttk.Label(attack_frame, text='Новая сумма').grid(row=0, column=4, padx=5)
        ttk.Entry(attack_frame, textvariable=self.attack_amount_var, width=14).grid(row=0, column=5, padx=5)
        ttk.Button(attack_frame, text='Изменить транзакцию', command=self.run_attack).grid(row=0, column=6, padx=8)

        self.info_label = ttk.Label(root, text='Готово', foreground='gray')
        self.info_label.pack(fill=tk.X, pady=4)

        blocks_frame = ttk.LabelFrame(root, text='Цепочка блоков', padding=10)
        blocks_frame.pack(fill=tk.BOTH, expand=True)

        self.blocks_text = tk.Text(blocks_frame, wrap='word', font=('Consolas', 10))
        self.blocks_text.pack(fill=tk.BOTH, expand=True)

    def create_transaction(self) -> None:
        try:
            tx = Transaction.create(
                contract_number=self.contract_var.get().strip(),
                sender=self.sender_var.get().strip(),
                receiver=self.receiver_var.get().strip(),
                passport_plain=self.passport_var.get().strip(),
                insurance_amount=float(self.insurance_var.get()),
                payout_percent=float(self.percent_var.get()),
            )
        except ValueError:
            messagebox.showerror('Ошибка', 'Проверьте числовые поля суммы и процента.')
            return

        if not tx.contract_number or not tx.sender or not tx.receiver or not self.passport_var.get().strip():
            messagebox.showerror('Ошибка', 'Заполните все поля транзакции.')
            return

        block = self.blockchain.add_transaction(tx)
        created = 'Да' if block else 'Нет (в пуле ожидания)'
        self.info_label.config(
            text=f'Транзакция {tx.transaction_id[:8]}... добавлена. Блок создан: {created}. Пул: {len(self.blockchain.transaction_pool)}'
        )
        self.refresh_blocks()

    def force_create_block(self) -> None:
        block = self.blockchain.create_block()
        if block:
            self.info_label.config(text=f'Создан блок #{block.index} вручную.')
        else:
            self.info_label.config(text='Пул пустой, блок не создан.')
        self.refresh_blocks()

    def validate_chain(self) -> None:
        ok, msg = self.blockchain.validate_chain()
        if ok:
            messagebox.showinfo('Проверка', f'✔ {msg}')
        else:
            messagebox.showerror('Проверка', f'❌ {msg}')

    def run_attack(self) -> None:
        try:
            block_id = int(self.attack_block_var.get())
            tx_id = int(self.attack_tx_var.get())
            amount = float(self.attack_amount_var.get())
        except ValueError:
            messagebox.showerror('Ошибка', 'Параметры атаки должны быть числами.')
            return

        result = self.attack.tamper_transaction(block_id, tx_id, amount)
        self.info_label.config(text=result)
        self.refresh_blocks()

    def refresh_blocks(self) -> None:
        self.blocks_text.delete('1.0', tk.END)
        for block in self.blockchain.chain:
            self.blocks_text.insert(tk.END, format_block(block) + '\n' + ('-' * 90) + '\n')

    def _start_interval_block_timer(self) -> None:
        block = self.blockchain.create_block_if_interval_elapsed()
        if block:
            self.info_label.config(text=f'Автоматически создан блок #{block.index} (таймер 10с).')
            self.refresh_blocks()
        self.after(1000, self._start_interval_block_timer)
