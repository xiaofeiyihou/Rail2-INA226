"""Bench acquisition for Pico / MicroPython. Use 3.3 V logic only.
The samples are raw counts and nominal conversions, before user calibration.
See the accompanying guide for the current-limited wiring and data formats.
"""
import time


def u16(bus, addr, reg):
    b = bus.readfrom_mem(addr, reg, 2)
    if len(b) != 2:
        raise OSError("short I2C read")
    return (b[0] << 8) | b[1]


def signed(n):
    return n - 65536 if n >= 32768 else n


def write16(bus, addr, reg, value):
    bus.writeto_mem(addr, reg, bytes((value >> 8, value & 255)))


def wait_bits(bus, addr, reg, mask, timeout_ms):
    start = time.ticks_ms()
    while time.ticks_diff(time.ticks_ms(), start) < timeout_ms:
        v = u16(bus, addr, reg)
        if v & mask:
            return v
        time.sleep_ms(1)
    raise OSError("conversion timeout")


class Rail2:
    addresses = (0x40, 0x41)

    def __init__(self, bus):
        self.bus = bus
        for addr in self.addresses:
            if u16(bus, addr, 0xfe) != 0x5449 or u16(bus, addr, 0xff) not in (0x2260, 0x2261):
                raise OSError("unexpected INA226 ID")

    def sample(self):
        # Both shunt and load-side bus; 4 averages, 1.1 ms each, triggered.
        # Read registers 01 and 02 directly. Registers 03/04 are not used.
        for addr in self.addresses:
            write16(self.bus, addr, 0, 0x4323)
        time.sleep_ms(7)
        codes, data = [], []
        for addr, scale in ((0x40, 0.05), (0x41, 0.0025)):
            wait_bits(self.bus, addr, 6, 8, 45)
            sh = signed(u16(self.bus, addr, 1))
            bv = u16(self.bus, addr, 2)
            if bv & 0x8000:
                raise OSError("invalid bus register")
            codes.extend((sh, bv))
            data.extend((sh * scale, bv * 0.00125))
        return codes, data


def line(model, stamp, pair):
    counts, data = pair
    return ",".join([model, str(stamp)] + [str(n) for n in counts] +
                    ["%.6f" % v for v in data])


def run(model):
    from machine import I2C, Pin
    if model != "Rail2":
        raise ValueError("board mismatch")
    cls = Rail2
    board = None
    elapsed = 0
    prev = time.ticks_ms()
    while True:
        now = time.ticks_ms()
        elapsed += time.ticks_diff(now, prev)
        prev = now
        try:
            if board is None:
                board = cls(I2C(0, sda=Pin(4), scl=Pin(5), freq=100000))
            print(line(model, elapsed, board.sample()))
            time.sleep_ms(max(1, 200 - time.ticks_diff(time.ticks_ms(), now)))
        except OSError as exc:
            # Do not replace missing or stale sensor values with a zero.
            print("#ERROR,%s,%s,%s" % (model, elapsed, exc))
            board = None
            time.sleep_ms(1000)
