from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from database import get_db
import models
import schemas

router = APIRouter(
    prefix="/chargers",
    tags=["Chargers"]
)


@router.post("/", response_model=schemas.ChargerResponse)
def add_charger(
    charger: schemas.ChargerCreate,
    db: Session = Depends(get_db)
):

    new_charger = models.Charger(
        charger_id=charger.charger_id,
        name=charger.name,
        location=charger.location,
        status="Available"
    )

    db.add(new_charger)
    db.commit()
    db.refresh(new_charger)

    return new_charger


@router.get("/", response_model=list[schemas.ChargerResponse])
def get_chargers(
    db: Session = Depends(get_db)
):

    chargers = db.query(models.Charger).all()

    return chargers


@router.get(
    "/{charger_id}",
    response_model=schemas.ChargerResponse
)
def get_charger(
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

    return charger


@router.put(
    "/{charger_id}/status",
    response_model=schemas.ChargerResponse
)
def update_charger_status(
    charger_id: int,
    status: str,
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

    charger.status = status

    db.commit()
    db.refresh(charger)

    return charger