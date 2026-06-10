from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from landscape_compiler_core import compile_from_spec_path  # noqa: E402


EXPECTED_SHA256 = {
    "cell-0": {
        "C0": "128d3d4257d98b3676c2de1a67699fa7ffac6f62c94ec38b55a645fc493b75e2",
        "ridge_mask": "841d34474e7bd95f50b8f42458113e71b27db031d5601ac1d2c7d7ceb7830960",
        "valley_mask": "4fe7b59af6de3b665b67788cc2f99892ab827efae3a467342b3bb4e3bc8e5bfe",
        "basin_labels": "fe72a7574d44bcf71f59e1ffea91ef981ae9d66898cb69713c85c1cece37c8b1",
    },
    "cell-1": {
        "C0": "0bbea61b938a3d9a9c328d194d0781bcd4979a23d630f381120ec6e50082e7b3",
        "ridge_mask": "bc57cd1bf2d230d56bef34e74acea4e93ef77203ee65b9d900b56b9bd8af419e",
        "valley_mask": "4fe7b59af6de3b665b67788cc2f99892ab827efae3a467342b3bb4e3bc8e5bfe",
        "basin_labels": "c47a692166d988ba0f62a71949386b97c25b21eef8fe725bb62cd083504134c5",
    },
    "cell-2": {
        "C0": "a7fe211c2dda998fb908f66b9e314f316787b67becf5be34a8c4f36db6ec53a0",
        "ridge_mask": "5ef89afe692fc5bbdc2b95256c28d98d913e256861e446aff24536b4b70f3132",
        "valley_mask": "4fe7b59af6de3b665b67788cc2f99892ab827efae3a467342b3bb4e3bc8e5bfe",
        "basin_labels": "ef17e28f46d6f3548cf593265a757d7266ba92bce4724c91785b8f0f9c11f9d2",
    },
    "cell-3": {
        "C0": "caf9105a8497e1cec3dec9c2a63851af86448ab7a72cc92fcc73f2e11ae74b04",
        "ridge_mask": "5ef89afe692fc5bbdc2b95256c28d98d913e256861e446aff24536b4b70f3132",
        "valley_mask": "dc261b6b0c9a8d911c777b30ed43b419766d178817956084fab84cfa7b4fe4bb",
        "basin_labels": "ef17e28f46d6f3548cf593265a757d7266ba92bce4724c91785b8f0f9c11f9d2",
    },
    "cell-4": {
        "C0": "2f48e0ea771080d2c1c36fc8c07b381107dd28293a8d24a69f0de5fc5d38c023",
        "ridge_mask": "2ba2b86e321bb434f0b33af4abe7156f3b41842c1ce442822e42ebd805f6a26f",
        "valley_mask": "20196c771579a035a302a1b185541a04847bd397eb4e17d0c93f692d21504ee7",
        "basin_labels": "0f62ea86f7e3da6b1d454eb408384d38f95b37ce9933f9837cbd50668f402179",
    },
}


def _sha256_array(arr: np.ndarray) -> str:
    payload = np.ascontiguousarray(arr).tobytes()
    return hashlib.sha256(payload).hexdigest()


def test_canonical_family_outputs_match_golden_hashes() -> None:
    for family, expected in EXPECTED_SHA256.items():
        spec_path = ROOT / "configs" / "landscapes" / f"{family}.json"
        compiled = compile_from_spec_path(spec_path, nx=128, ny=128, dx=0.1)["compiled"]

        for key, expected_hash in expected.items():
            arr = np.asarray(compiled[key])
            if arr.dtype == bool:
                arr = arr.astype(np.uint8)
            got_hash = _sha256_array(arr)
            assert got_hash == expected_hash, f"{family}:{key} hash mismatch"
