import asyncio
import logging
from smeller.config.config import DeviceConfig, AppConfig
from smeller.controllers.device_controller import DeviceController
from smeller.communication.factory import create_communication
from smeller.utils.events import EventHandler
from smeller.communication.bluetooth_com import BluetoothDeviceController

logging.basicConfig(level=logging.INFO)

async def main():
    # Шаг 1 — найти устройство по Bluetooth
    bt_controller = BluetoothDeviceController()
    print("Ищем Bluetooth устройства...")
    devices = await bt_controller.discover_devices()

    if not devices:
        print("Устройства не найдены!")
        return

    for i, d in enumerate(devices):
        print(f"{i}: {d.name} | MAC: {d.mac} | COM: {d.com_port}")

    selected = devices[0]
    print(f"\nПодключаемся к: {selected.name}")

    # Шаг 2 — подключиться
    config = DeviceConfig()
    event_handler = EventHandler()
    communication = create_communication(config, 'bluetooth')
    controller = DeviceController(communication, config, event_handler)

    connected = await controller.connect(
        connection_type='bluetooth',
        device_info=selected
    )

    if not connected:
        print("Не удалось подключиться!")
        return

    print("Подключено!")

    # Шаг 3 — распылить 10-й картридж
    await controller.set_aroma_parameters(idAroma=10, onTick=500, offTick=2000)
    response = await controller.aroma_on(idAroma=10)
    print(f"Ответ: {response}")

    await asyncio.sleep(2)

    await controller.aroma_off(idAroma=10)
    await controller.disconnect()
    print("Готово!")

asyncio.run(main())
