"""Packet builder for the BLE dry-cleaning wiper rail (ESP32 GATT characteristic)."""

VALID_COMMANDS = {
    "START": 0x11,
    "PARK": 0x12,
    "STATUS": 0x13,
}


def crc8_smbus(payload: bytes) -> int:
    crc = 0x00
    for byte in payload:
        crc ^= byte
        for _ in range(8):
            if crc & 0x80:
                crc = ((crc << 1) ^ 0x07) & 0xFF
            else:
                crc = (crc << 1) & 0xFF
    return crc


def build_frame(command: str, passes: int = 1, seq: int = 0) -> bytes:
    cmd = command.upper()
    if cmd not in VALID_COMMANDS:
        raise ValueError(f"Unsupported rail command: {command}")
    if not 1 <= passes <= 4:
        raise ValueError("Dry-wipe pass count must stay between 1 and 4")
    body = bytes([0xA5, VALID_COMMANDS[cmd], passes & 0xFF, seq & 0xFF])
    return body + bytes([crc8_smbus(body)])
