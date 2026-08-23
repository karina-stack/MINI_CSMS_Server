from fastapi import FastAPI
from database import engine, Base, SessionLocal
import models

app = FastAPI()

Base.metadata.create_all(bind=engine)


@app.get("/")
def home():
    return {"message": "Mini CSMS is running!"}


@app.post("/chargers")
def add_charger(
    charger_id: int,
    name: str,
    location: str
):
    db = SessionLocal()

    charger = models.Charger(
        charger_id=charger_id,
        name=name,
        location=location,
        status="Available"
    )

    db.add(charger)
    db.commit()
    db.refresh(charger)

    db.close()

    return {
        "message": "Charger added successfully",
        "charger": {
            "charger_id": charger.charger_id,
            "name": charger.name,
            "location": charger.location,
            "status": charger.status
        }
    }


@app.get("/chargers")
def get_chargers():
    db = SessionLocal()

    chargers = db.query(models.Charger).all() #ye database se chargers la raha hai

    db.close()

    return chargers


@app.get("/chargers/{charger_id}")
def get_charger(charger_id: int):

    db = SessionLocal()

    charger = db.query(models.Charger).filter(
        models.Charger.charger_id == charger_id
    ).first()

    db.close()

    if charger:
        return charger

    return {"message": "Charger not found"}


@app.put("/chargers/{charger_id}/status")
def update_charger_status(charger_id: int, status: str):

    db = SessionLocal()

    charger = db.query(models.Charger).filter(
        models.Charger.charger_id == charger_id
    ).first()

    if not charger:
        db.close()
        return {"message": "Charger not found"}

    charger.status = status

    db.commit()
    db.refresh(charger)

    db.close()

    return {
        "message": "Charger status updated successfully",
        "charger": charger
    }

@app.post("/transactions/start")
def start_transaction(charger_id: int):

    db = SessionLocal()

    charger = db.query(models.Charger).filter(
        models.Charger.charger_id == charger_id
    ).first()

    if not charger:
        db.close()
        return {"message": "Charger not found"}

    if charger.status != "Available":
        db.close()
        return {"message": "Charger is not available"}

    transaction = models.Transaction(
        charger_id=charger_id,
        status="Active"
    )

    db.add(transaction)

    charger.status = "Charging"

    db.commit()
    db.refresh(transaction)

    db.close()

    return {
        "message": "Charging started successfully",
        "transaction": transaction
    }

@app.put("/transactions/{transaction_id}/stop")
def stop_transaction(transaction_id: int):

    db = SessionLocal()

    transaction = db.query(models.Transaction).filter(
        models.Transaction.transaction_id == transaction_id
    ).first()

    if not transaction:
        db.close()
        return {"message": "Transaction not found"}

    if transaction.status != "Active":
        db.close()
        return {"message": "Transaction is not active"}

    transaction.status = "Completed"

    charger = db.query(models.Charger).filter(
        models.Charger.charger_id == transaction.charger_id
    ).first()

    if charger:
        charger.status = "Available"

    db.commit()
    db.refresh(transaction)

    db.close()

    return {
        "message": "Charging stopped successfully",
        "transaction": transaction
    }

@app.get("/transactions")
def get_transactions():

    db = SessionLocal()

    transactions = db.query(models.Transaction).all()

    db.close()

    return transactions

@app.get("/transactions/{transaction_id}")
def get_transaction(transaction_id: int):

    db = SessionLocal()

    transaction = db.query(models.Transaction).filter(
        models.Transaction.transaction_id == transaction_id
    ).first()

    db.close()

    if transaction:
        return transaction

    return {"message": "Transaction is not found"}