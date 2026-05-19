from decimal import Decimal
from typing import Optional
import uuid

from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.payments import (
    Wallet,
    Transaction,
    TransactionType,
    TransactionStatus,
)


class WalletService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_or_create_wallet(self, user_id: str) -> Wallet:
        result = await self.db.execute(
            select(Wallet).where(Wallet.user_id == user_id)
        )
        wallet = result.scalar_one_or_none()
        if wallet is None:
            wallet = Wallet(
                id=uuid.uuid4(),
                user_id=user_id,
                balance=Decimal("0.00"),
                pending_balance=Decimal("0.00"),
                lifetime_earnings=Decimal("0.00"),
                currency="USD",
            )
            self.db.add(wallet)
            await self.db.commit()
            await self.db.refresh(wallet)
        return wallet

    async def get_wallet(self, user_id: str) -> Optional[Wallet]:
        result = await self.db.execute(
            select(Wallet).where(Wallet.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def add_balance(
        self,
        wallet_id: uuid.UUID,
        amount: Decimal,
        transaction_type: TransactionType,
        reference_type: Optional[str] = None,
        reference_id: Optional[str] = None,
        metadata: Optional[dict] = None,
    ) -> Transaction:
        result = await self.db.execute(
            select(Wallet).where(Wallet.id == wallet_id)
        )
        wallet = result.scalar_one_or_none()
        if wallet is None:
            raise ValueError("Wallet not found")

        fee = amount * Decimal("0.00")
        net_amount = amount - fee

        wallet.balance += amount
        wallet.lifetime_earnings += amount

        transaction = Transaction(
            id=uuid.uuid4(),
            wallet_id=wallet_id,
            type=transaction_type,
            amount=amount,
            fee=fee,
            net_amount=net_amount,
            currency=wallet.currency,
            status=TransactionStatus.completed,
            reference_type=reference_type,
            reference_id=reference_id,
            metadata=metadata or {},
        )
        self.db.add(transaction)
        await self.db.commit()
        await self.db.refresh(transaction)
        return transaction

    async def subtract_balance(
        self,
        wallet_id: uuid.UUID,
        amount: Decimal,
        transaction_type: TransactionType,
        reference_type: Optional[str] = None,
        reference_id: Optional[str] = None,
        metadata: Optional[dict] = None,
    ) -> Transaction:
        result = await self.db.execute(
            select(Wallet).where(Wallet.id == wallet_id)
        )
        wallet = result.scalar_one_or_none()
        if wallet is None:
            raise ValueError("Wallet not found")

        if wallet.balance < amount:
            raise ValueError("Insufficient balance")

        fee = Decimal("0.00")
        net_amount = amount - fee

        wallet.balance -= amount

        transaction = Transaction(
            id=uuid.uuid4(),
            wallet_id=wallet_id,
            type=transaction_type,
            amount=amount,
            fee=fee,
            net_amount=net_amount,
            currency=wallet.currency,
            status=TransactionStatus.completed,
            reference_type=reference_type,
            reference_id=reference_id,
            metadata=metadata or {},
        )
        self.db.add(transaction)
        await self.db.commit()
        await self.db.refresh(transaction)
        return transaction

    async def get_transactions(
        self,
        wallet_id: uuid.UUID,
        limit: int = 20,
        offset: int = 0,
        type_filter: Optional[str] = None,
    ):
        query = select(Transaction).where(
            Transaction.wallet_id == wallet_id
        )
        if type_filter:
            query = query.where(Transaction.type == type_filter)
        query = query.order_by(Transaction.created_at.desc()).limit(
            limit
        ).offset(offset)
        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_transaction(
        self, transaction_id: uuid.UUID
    ) -> Optional[Transaction]:
        result = await self.db.execute(
            select(Transaction).where(Transaction.id == transaction_id)
        )
        return result.scalar_one_or_none()
