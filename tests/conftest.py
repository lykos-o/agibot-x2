import pytest

from hooman_sim.simulation import HoomanSimulation


@pytest.fixture(scope="session")
def sim() -> HoomanSimulation:
    return HoomanSimulation()
