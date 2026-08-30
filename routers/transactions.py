from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from datetime import datetime
from database import get_db
import models
import schemas

router = APIRouter(
    prefix="/transactions",
    tags=["Transactions"]
)


@router.post(
    "/start",
    response_model=schemas.TransactionResponse
)
def start_transaction(
    charger_id: int,
    db: Session = Depends(get_db)
):

    charger = db.query(models.Charger).filter(
        models.Charger.charger_id == charger_id
    ).first()

    if not charger:
        raise HTTPException(
            status_code=404,
            detail="Charger not found"
        )

    if charger.status != "Available":
        raise HTTPException(
            status_code=400,
            detail="Charger is not available"
        )

    transaction = models.Transaction(
        charger_id=charger_id,
        status="Active",
        start_time=datetime.now()
    )

    db.add(transaction)

    charger.status = "Charging"

    db.commit()
    db.refresh(transaction)

    return transaction


@router.put(
    "/{transaction_id}/stop",
    response_model=schemas.TransactionResponse
)
def stop_transaction(
    transaction_id: int,
    db: Session = Depends(get_db)
):

    transaction = db.query(models.Transaction).filter(
        models.Transaction.transaction_id == transaction_id
    ).first()

    if not transaction:
        raise HTTPException(
            status_code=404,
            detail="Transaction not found"
        )

    if transaction.status != "Active":
        raise HTTPException(
            status_code=400,
            detail="Transaction is not active"
        )

    transaction.status = "Completed"
    transaction.stop_time = datetime.now()

    charger = db.query(models.Charger).filter(
        models.Charger.charger_id == transaction.charger_id
    ).first()

    if charger:
        charger.status = "Available"

    db.commit()
    db.refresh(transaction)

    return transaction


@router.get(
    "/",
    response_model=list[schemas.TransactionResponse]
)
def get_transactions(
    db: Session = Depends(get_db)
):

    transactions = db.query(models.Transaction).all()

    return transactions


@router.get(
    "/{transaction_id}",
    response_model=schemas.TransactionResponse
)
def get_transaction(
    transaction_id: int,
    db: Session = Depends(get_db)
):

    transaction = db.query(models.Transaction).filter(
        models.Transaction.transaction_id == transaction_id
    ).first()

    if not transaction:
        raise HTTPException(
            status_code=404,
            detail="Transaction not found"
        )

    return transaction

@router.get(
    "/{transaction_id}/meter-values"
)
def get_meter_values(
    transaction_id: int,
    db: Session = Depends(get_db)
):

    transaction = db.query(models.Transaction).filter(
        models.Transaction.transaction_id == transaction_id
    ).first()

    if not transaction:
        raise HTTPException(
            status_code=404,
            detail="Transaction not found"
        )

    meter_values = db.query(models.MeterValue).filter(
        models.MeterValue.transaction_id == transaction_id
    ).all()

    return meter_values