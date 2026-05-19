"""
Type definitions and constants.
"""

from enum import Enum
from typing import TypeVar, Generic

# Type variables
T = TypeVar("T")


class PredictionLabel(str, Enum):
    """Prediction labels."""

    BENIGN = "BENIGN"
    ATTACK = "ATTACK"


class AttackType(str, Enum):
    """Attack types from dataset."""

    BENIGN = "BENIGN"
    FTP_PATATOR = "FTP-Patator"
    SSH_PATATOR = "SSH-Patator"
    DOS_HULK = "DoS Hulk"
    DOS_SLOWHTTPTEST = "DoS SlowHTTPTest"
    DOS_GOLDENYE = "DoS GoldenEye"
    DOS_SLOWLORIS = "DoS Slowloris"
    HEARTBLEED = "Heartbleed"
    WEB_ATTACK_XSS = "Web Attack – Xss"
    WEB_ATTACK_SQL_INJECTION = "Web Attack – SQL Injection"
    WEB_ATTACK_BRUTE_FORCE = "Web Attack – Brute Force"
    BOTNET = "Bot"
    INFILTRATION = "Infiltration"
    PORT_SCAN = "PortScan"


class PipelineStatus(str, Enum):
    """Pipeline status."""

    IDLE = "IDLE"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    ERROR = "ERROR"
    COMPLETED = "COMPLETED"
