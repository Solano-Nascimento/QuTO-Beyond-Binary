"""Verify historical metadata selection with no authentication or network."""
from types import SimpleNamespace
from uuid import uuid4

from iqm.station_control.interface.models.dynamic_quantum_architecture import GateInfo
from iqm.station_control.interface.models.observation_set import ObservationSetType

from src.emerald_metrics import CAL, FAMILIES, inspect_history


def test_read_only_history():
    fields = [dict(dut_field=f"metrics.ssro.{f}.{q}.error_{d}", value=.02, invalid=False)
              for f in FAMILIES for q in ["QB1", "QB2"] for d in ["0_to_1", "1_to_0"]]
    snapshot = dict(describes_id=str(CAL), invalid=False, observation_set_id=str(uuid4()),
                    observation_set_type="quality-metric-set", observations=fields)
    gate = GateInfo(implementations={"constant": {"loci": (("QB1",), ("QB2",))},
                                     "other": {"loci": (("QB2",),)}},
                    default_implementation="constant", override_default_implementation={("QB2",): "other"})

    class Client:
        def get_dynamic_quantum_architecture(self, uid):
            assert uid == CAL
            return SimpleNamespace(calibration_set_id=uid, qubits=["QB1", "QB2"], gates={"measure": gate})

        def get_quality_metric_set(self, uid):
            assert uid == CAL
            return SimpleNamespace(describes_id=uid, invalid=False,
                                   observation_set_type=ObservationSetType("quality-metric-set"),
                                   observation_set_id=snapshot["observation_set_id"],
                                   observations=[SimpleNamespace(**o) for o in fields])

    report = inspect_history(Client(), snapshot, ["QB1", "QB2"])
    assert report["measurement_defaults"]["measure"] == {"QB1": "constant", "QB2": "other"}
    assert report["same_quality_set_id"]
    assert report["max_abs_rate_change"] == dict.fromkeys(FAMILIES, 0)


def test_errors_are_redacted_and_wrong_calibration_rejected():
    class Client:
        def get_dynamic_quantum_architecture(self, uid):
            raise PermissionError("secret")

        def get_quality_metric_set(self, uid):
            return SimpleNamespace(describes_id=uuid4())

    report = inspect_history(Client(), {}, ["QB1"])
    assert report["architecture_error"] == "PermissionError"
    assert report["quality_error"] == "ValueError"
    assert "secret" not in str(report)
