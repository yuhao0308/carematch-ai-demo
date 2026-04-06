from data.store import (
    get_all_clients,
    get_all_caregivers,
    get_client_by_id,
    get_caregiver_by_id,
    reload_data,
)


class TestDataStore:
    def test_loads_20_clients(self):
        assert len(get_all_clients()) == 23

    def test_loads_50_caregivers(self):
        assert len(get_all_caregivers()) == 50

    def test_get_client_by_id(self):
        client = get_client_by_id("client_001")
        assert client is not None
        assert client.name == "Miriam Goldstein"

    def test_get_caregiver_by_id(self):
        cg = get_caregiver_by_id("cg_002")
        assert cg is not None
        assert cg.name == "Rachel Levy"

    def test_missing_id_returns_none(self):
        assert get_client_by_id("nonexistent") is None
        assert get_caregiver_by_id("nonexistent") is None

    def test_reload_data(self):
        reload_data()
        assert len(get_all_clients()) == 23
        assert len(get_all_caregivers()) == 50
