"""BB84 quantum key distribution (classical simulation).

Implements the two tasks named in the project abstract:
  1. Qubit computation  - Alice encodes random bits in random bases.
  2. Basis measurement  - Bob measures in random bases; mismatched bases give
                          a random outcome (this is what makes eavesdropping
                          detectable).

Then: sifting -> QBER estimation on a public sample -> abort if an eavesdropper
is suspected -> privacy amplification (SHA3-256) into a 256-bit AES key.

NOTE: this is a *simulation* of the quantum channel using the OS CSPRNG. It
demonstrates the protocol logic; it is not real quantum hardware.
"""
import hashlib
import secrets
from dataclasses import dataclass

QBER_THRESHOLD = 0.11  # standard BB84 abort threshold (~11%)
KEY_BITS = 256
MAX_ATTEMPTS = 3


class EavesdropperDetected(Exception):
    def __init__(self, qber: float):
        super().__init__(f"Eavesdropper suspected (QBER {qber:.1%} > {QBER_THRESHOLD:.0%})")
        self.qber = qber


class InsufficientKeyMaterial(Exception):
    pass


@dataclass
class QKDResult:
    key: bytes
    qubits_sent: int
    sifted_len: int
    sample_size: int
    qber: float
    keys_agree: bool
    eavesdropper_simulated: bool
    attempts: int = 1

    def summary(self) -> dict:
        return {
            "qubits_sent": self.qubits_sent,
            "sifted_bits": self.sifted_len,
            "qber_sample": self.sample_size,
            "qber": round(self.qber, 4),
            "key_bits": len(self.key) * 8,
            "attempts": self.attempts,
            "eavesdropper_simulated": self.eavesdropper_simulated,
        }


def _rand_bits(n: int) -> list:
    return [secrets.randbits(1) for _ in range(n)]


def _pack(bits) -> bytes:
    out = bytearray((len(bits) + 7) // 8)
    for i, b in enumerate(bits):
        if b:
            out[i // 8] |= 1 << (i % 8)
    return bytes(out)


def _single_run(n_qubits: int, eavesdropper: bool, sample_fraction: float,
                channel_noise: float) -> QKDResult:
    alice_bits = _rand_bits(n_qubits)
    alice_bases = _rand_bits(n_qubits)   # 0 = rectilinear (+), 1 = diagonal (x)
    bob_bases = _rand_bits(n_qubits)

    bob_bits = []
    for bit, a_basis, b_basis in zip(alice_bits, alice_bases, bob_bases):
        state_bit, state_basis = bit, a_basis
        if eavesdropper:  # intercept-resend attack
            e_basis = secrets.randbits(1)
            measured = state_bit if e_basis == state_basis else secrets.randbits(1)
            state_bit, state_basis = measured, e_basis
        result = state_bit if b_basis == state_basis else secrets.randbits(1)
        if channel_noise and secrets.randbelow(10_000) < int(channel_noise * 10_000):
            result ^= 1
        bob_bits.append(result)

    # Sifting: keep positions where bases matched (announced publicly).
    sifted = [i for i in range(n_qubits) if alice_bases[i] == bob_bases[i]]

    # Public sample to estimate the error rate; sampled bits are discarded.
    k = max(1, int(len(sifted) * sample_fraction))
    sample_idx = set(secrets.SystemRandom().sample(sifted, k))
    errors = sum(1 for i in sample_idx if alice_bits[i] != bob_bits[i])
    qber = errors / k

    if qber > QBER_THRESHOLD:
        raise EavesdropperDetected(qber)

    remaining = [i for i in sifted if i not in sample_idx]
    if len(remaining) < KEY_BITS + 64:
        raise InsufficientKeyMaterial()

    a_key = [alice_bits[i] for i in remaining]
    b_key = [bob_bits[i] for i in remaining]
    # Privacy amplification: compress the raw key into a uniform 256-bit key.
    key = hashlib.sha3_256(b"qsec-bb84-pa" + _pack(a_key)).digest()
    return QKDResult(
        key=key, qubits_sent=n_qubits, sifted_len=len(sifted), sample_size=k,
        qber=qber, keys_agree=(a_key == b_key), eavesdropper_simulated=eavesdropper,
    )


def run_bb84(n_qubits: int = 1536, eavesdropper: bool = False,
             sample_fraction: float = 0.25, channel_noise: float = 0.0) -> QKDResult:
    """Run BB84, retrying if too little key material was sifted.

    Raises EavesdropperDetected immediately if QBER exceeds the threshold:
    the key is discarded and nothing is sent.
    """
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            res = _single_run(n_qubits, eavesdropper, sample_fraction, channel_noise)
            res.attempts = attempt
            return res
        except InsufficientKeyMaterial:
            n_qubits *= 2
    raise InsufficientKeyMaterial("Could not generate enough key material")
