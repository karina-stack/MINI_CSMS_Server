from database import SessionLocal
import models
from datetime import datetime
import json
from fastapi import WebSocket


class ConnectionManager:

    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def send_message(
        self,
        websocket: WebSocket,
        message
    ):
        await websocket.send_text(
            json.dumps(message)
        )


manager = ConnectionManager()


async def handle_ocpp_message(
    websocket: WebSocket,
    message
):

    message_type = message[0]
    message_id = message[1]

    # OCPP CALL message
    if message_type == 2:

        action = message[2]
        payload = message[3]

        # BootNotification
        if action == "BootNotification":

            print("BootNotification received")

            print(
                "Vendor:",
                payload.get("chargePointVendor")
            )

            print(
                "Model:",
                payload.get("chargePointModel")
            )

            response = [
                3,
                message_id,
                {
                    "status": "Accepted",
                    "currentTime": datetime.now().isoformat(),
                    "interval": 60
                }
            ]

            await manager.send_message(
                websocket,
                response
            )

        # StatusNotification
        elif action == "StatusNotification":

            print("StatusNotification received")

            connector_id = payload.get("connectorId")
            status = payload.get("status")

            print(
                "Connector:",
                connector_id
            )

            print(
                "Status:",
                status
            )

            # Update charger status in database
            db = SessionLocal()

            charger = db.query(models.Charger).filter(
                models.Charger.charger_id == connector_id
            ).first()

            if charger:
                charger.status = status
                db.commit()

                print(
                    "Charger status updated:",
                    status
                )

            db.close()

            response = [
                3,
                message_id,
                {}
            ]

            await manager.send_message(
                websocket,
                response
            )

        # StartTransaction
        elif action == "StartTransaction":

            print("StartTransaction received")

            print(
                "Connector:",
                payload.get("connectorId")
            )

            print(
                "Meter Start:",
                payload.get("meterStart")
            )

            charger_id = payload.get("connectorId")

            db = SessionLocal()

            charger = db.query(models.Charger).filter(
                models.Charger.charger_id == charger_id
            ).first()

            if not charger:

                db.close()

                response = [
                    3,
                    message_id,
                    {
                        "transactionId": 0,
                        "idTagInfo": {
                            "status": "Invalid"
                        }
                    }
                ]

                await manager.send_message(
                    websocket,
                    response
                )

                return

            transaction = models.Transaction(
                charger_id=charger_id,
                status="Active",
                start_time=datetime.now()
            )

            db.add(transaction)

            charger.status = "Charging"

            db.commit()
            db.refresh(transaction)

            transaction_id = transaction.transaction_id

            db.close()

            print(
                "Transaction created:",
                transaction_id
            )

            response = [
                3,
                message_id,
                {
                    "transactionId": transaction_id,
                    "idTagInfo": {
                        "status": "Accepted"
                    }
                }
            ]

            await manager.send_message(
                websocket,
                response
            )

        # StopTransaction
        elif action == "StopTransaction":

            print("StopTransaction received")

            print(
                "Transaction ID:",
                payload.get("transactionId")
            )

            print(
                "Meter Stop:",
                payload.get("meterStop")
            )

            transaction_id = payload.get("transactionId")

            db = SessionLocal()

            transaction = db.query(models.Transaction).filter(
                models.Transaction.transaction_id == transaction_id
            ).first()

            if not transaction:

                db.close()

                response = [
                    3,
                    message_id,
                    {
                        "status": "Invalid"
                    }
                ]

                await manager.send_message(
                    websocket,
                    response
                )

                return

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

            print(
                "Transaction completed:",
                transaction_id
            )

            response = [
                3,
                message_id,
                {}
            ]

            await manager.send_message(
                websocket,
                response
            )

        # MeterValues
        elif action == "MeterValues":

            print("MeterValues received")

            transaction_id = payload.get("transactionId")

            meter_value = payload.get("meterValue", [])

            if meter_value:

                sampled_value = meter_value[0].get(
                    "sampledValue",
                    []
                )

                energy_wh = 0

                for value in sampled_value:

                    if value.get(
                        "measurand"
                    ) == "Energy.Active.Import.Register":

                        energy_wh = int(
                            float(
                                value.get("value", 0)
                            )
                        )

                db = SessionLocal()

                meter = models.MeterValue(
                    transaction_id=transaction_id,
                    timestamp=datetime.now(),
                    energy_wh=energy_wh
                )

                db.add(meter)
                db.commit()

                db.close()

                print(
                    "Meter value saved:",
                    energy_wh,
                    "Wh"
                )

            response = [
                3,
                message_id,
                {}
            ]

            await manager.send_message(
                websocket,
                response
            )