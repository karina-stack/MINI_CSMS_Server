from fastapi import FastAPI, HTTPException
from datetime import datetime
from database import engine, Base, SessionLocal
import models
import schemas

app = FastAPI()

Base.metadata.create_all(bind=engine)


@app.get("/")
def home():
    return {"message": "Mini CSMS is running!"}


@app.post("/chargers", response_model=schemas.ChargerResponse)
def add_charger(charger: schemas.ChargerCreate):

    db = SessionLocal()

    new_charger = models.Charger(
        charger_id=charger.charger_id,
        name=charger.name,
        location=charger.location,
        status="Available"
    )

    db.add(new_charger)
    db.commit()
    db.refresh(new_charger)

    db.close()

    return new_charger


@app.get("/chargers", response_model=list[schemas.ChargerResponse])
def get_chargers():
    db = SessionLocal()

    chargers = db.query(models.Charger).all() #ye database se chargers la raha hai

    db.close()

    return chargers


@app.get(
    "/chargers/{charger_id}",
    response_model=schemas.ChargerResponse
)
def get_charger(charger_id: int):

    db = SessionLocal()

    charger = db.query(models.Charger).filter(
        models.Charger.charger_id == charger_id
    ).first()

    db.close()

    if not charger:
        raise HTTPException(
            status_code=404,
            detail="Charger not found"
    )
    return charger

@app.put(
    "/chargers/{charger_id}/status",
    response_model=schemas.ChargerResponse
)
def update_charger_status(charger_id: int, status: str):

    db = SessionLocal()

    charger = db.query(models.Charger).filter(
        models.Charger.charger_id == charger_id
    ).first()

    if not charger:
        db.close()
        raise HTTPException(
            status_code=404,
            detail="Charger not found"
        )

    charger.status = status

    db.commit()
    db.refresh(charger)

    db.close()

    return charger

@app.post("/transactions/start", response_model=schemas.TransactionResponse)
def start_transaction(charger_id: int):

    db = SessionLocal()

    charger = db.query(models.Charger).filter(
        models.Charger.charger_id == charger_id
    ).first()

    if not charger:
        db.close()
        raise HTTPException(status_code=404, detail="Charger not found")

    if charger.status != "Available":
        db.close()
        raise HTTPException(status_code=400, detail="Charger is not available")

    transaction = models.Transaction(
        charger_id=charger_id,
        status="Active",
        start_time=datetime.now()
    )

    db.add(transaction)

    charger.status = "Charging"

    db.commit()
    db.refresh(transaction)

    db.close()

    return transaction


@app.put(
    "/transactions/{transaction_id}/stop",
    response_model=schemas.TransactionResponse
)
def stop_transaction(transaction_id: int):

    db = SessionLocal()

    transaction = db.query(models.Transaction).filter(
        models.Transaction.transaction_id == transaction_id
    ).first()

    if not transaction:
        db.close()
        raise HTTPException(status_code=404, detail="Transaction not found")

    if transaction.status != "Active":
        db.close()
        raise HTTPException(status_code=400, detail="Transaction is not active")

    transaction.status = "Completed"
    transaction.stop_time = datetime.now()

    charger = db.query(models.Charger).filter(
        models.Charger.charger_id == transaction.charger_id
    ).first()

    if charger:
        charger.status = "Available"

    db.commit()
    db.refresh(transaction)

    db.close()

    return transaction

@app.get("/transactions", response_model=list[schemas.TransactionResponse])
def get_transactions():

    db = SessionLocal()

    transactions = db.query(models.Transaction).all()

    db.close()

    return transactions

@app.get(
    "/transactions/{transaction_id}",
    response_model=schemas.TransactionResponse
)
def get_transaction(transaction_id: int):

    db = SessionLocal()

    transaction = db.query(models.Transaction).filter(
        models.Transaction.transaction_id == transaction_id
    ).first()

    if not transaction:
        db.close()
        raise HTTPException(
            status_code=404,
            detail="Transaction not found"
        )

    db.close()

    return transaction