import asyncio
import json
import websockets


async def simulate_charger(charger_id: int):

    uri = "ws://127.0.0.1:8000/ws"

    async with websockets.connect(uri) as websocket:

        print(f"Charger {charger_id} connected to CSMS")

        # OCPP BootNotification
        boot_notification = [
            2,
            "msg-001",
            "BootNotification",
            {
                "chargePointVendor": "MiniCSMS",
                "chargePointModel": "VirtualCharger"
            }
        ]

        await websocket.send(
            json.dumps(boot_notification)
        )

        print("BootNotification sent")

        response = await websocket.recv()

        print("CSMS response:")
        print(response)


        # OCPP StatusNotification
        status_notification = [
            2,
            "msg-002",
            "StatusNotification",
            {
                "connectorId": 1,
                "status": "Available"
            }
        ]

        await websocket.send(
            json.dumps(status_notification)
        )

        print("StatusNotification sent")

        response = await websocket.recv()

        print("CSMS response:")
        print(response)


        # OCPP StartTransaction
        start_transaction = [
            2,
            "msg-003",
            "StartTransaction",
            {
                "connectorId": 1,
                "idTag": "USER001",
                "meterStart": 0
            }
        ]

        await websocket.send(
            json.dumps(start_transaction)
        )

        print("StartTransaction sent")

        response = await websocket.recv()

        print("CSMS response:")
        print(response)


        # Get transaction ID from CSMS response
        response_data = json.loads(response)

        transaction_id = response_data[2]["transactionId"]

        print("Transaction ID received:", transaction_id)


        # Simulate charging and send MeterValues
        print("Charging started...")

        for energy in [20, 40, 60, 80]:

            meter_values = [
                2,
                f"msg-meter-{energy}",
                "MeterValues",
                {
                    "transactionId": transaction_id,
                    "meterValue": [
                        {
                            "timestamp": "2026-08-29T23:00:00Z",
                            "sampledValue": [
                                {
                                    "measurand": "Energy.Active.Import.Register",
                                    "value": str(energy),
                                    "unit": "Wh"
                                }
                            ]
                        }
                    ]
                }
            ]

            await websocket.send(
                json.dumps(meter_values)
            )

            print(f"MeterValues sent: {energy} Wh")

            response = await websocket.recv()

            print("CSMS response:")
            print(response)

            await asyncio.sleep(1)


        # OCPP StopTransaction
        stop_transaction = [
            2,
            "msg-004",
            "StopTransaction",
            {
                "transactionId": transaction_id,
                "meterStop": 100
            }
        ]

        await websocket.send(
            json.dumps(stop_transaction)
        )

        print("StopTransaction sent")

        response = await websocket.recv()

        print("CSMS response:")
        print(response)


async def main():

    await simulate_charger(1)


if __name__ == "__main__":
    asyncio.run(main())