from datetime import datetime, timezone
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict

class Quality(str, Enum):
    GOOD = "good"
    INVALID = "invalid"
    UNKNOWN = "unknown"

class Source(str, Enum):
    MOCK = "mock"
    DECODED = "decoded"

class RegisterObservation(BaseModel):
    """One register/parameter observation derived from an observed Modbus response."""
    model_config = ConfigDict(extra="forbid")

    station_id: int = Field(ge=1, le=247)
    function_code: int = Field(ge=1, le=127)
    register_address: int = Field(ge=0, le=65535)
    register_count: int = Field(default=1, ge=1, le=125)
    parameter_id: Optional[str] = None
    raw_value: Optional[int] = Field(default=None, ge=0, le=65535)
    engineering_value: Optional[float] = None
    unit: Optional[str] = None
    scale_factor: Optional[float] = None
    quality: Quality = Quality.UNKNOWN
    source: Source = Source.MOCK
    observed_at: datetime
    transaction_id: str

class TelemetryReport(BaseModel):
    """A report envelope. Sequence increments once per report, not per parameter."""
    model_config = ConfigDict(extra="forbid")

    schema_version: str = "1.0"
    device_id: str
    machine_id: str
    boot_id: str
    boot_timestamp: datetime
    sequence: int = Field(ge=1)
    observed_at: datetime
    observations: list[RegisterObservation]

def utc_now() -> datetime:
    return datetime.now(timezone.utc)