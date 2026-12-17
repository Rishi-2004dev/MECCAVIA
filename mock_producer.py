"""
MILESTONE: Continuous MQTT Telemetry Publishing

This file provides synthetic telemetry for testing the MQTT
publishing pipeline.

It is intentionally included in this repository so the
milestone can be reproduced independently.

This is NOT production sensor acquisition code.
"""

"""Send illustrative mock reports. Values/registers are NOT factory facts."""

import time
import uuid
import random
from datetime import datetime, timezone

from schemas import TelemetryReport, RegisterObservation, Quality, Source


DEVICE_ID = "esp32-extruder-01"
MACHINE_ID = "extruder-01"

# These remain constant for one execution of the program.
BOOT_ID = str(uuid.uuid4())
BOOT_TIMESTAMP = datetime.now(timezone.utc)


def create_report(sequence: int, temperature: float) -> TelemetryReport:
    """Create and return one synthetic telemetry report."""

    now = datetime.now(timezone.utc)

    report = TelemetryReport(
        device_id=DEVICE_ID,
        machine_id=MACHINE_ID,
        boot_id=BOOT_ID,
        boot_timestamp=BOOT_TIMESTAMP,
        sequence=sequence,
        observed_at=now,
        observations=[
            RegisterObservation(
                station_id=1,
                function_code=3,
                register_address=100,  # MOCK address only
                register_count=1,
                parameter_id="zone_3_temperature",  # MOCK mapping only
                raw_value=round(temperature / 0.1),
                engineering_value=temperature,
                unit="degC",
                scale_factor=0.1,
                quality=Quality.GOOD,
                source=Source.MOCK,
                observed_at=now,
                transaction_id=f"mock-tx-{sequence}",
            )
        ],
    )

    return report




def generate_reports():
    sequence = 0
    temperature=150.0

    while True:
        sequence += 1
        temperature += random.uniform(-0.2,0.2)
        temperature = max(145.0, min(155.0, temperature))

        report = create_report(
            sequence=sequence,
            temperature=temperature,
        )

        yield report
        time.sleep(1)

def main():
    for report in generate_reports():
        print(report.model_dump_json())


if __name__ == "__main__":
    main()
