from core.config import NEIGHBORHOOD_ADJACENCY, get_proximity_factor


class TestNeighborhoodAdjacency:
    def test_same_neighborhood_returns_1(self):
        for name in NEIGHBORHOOD_ADJACENCY:
            assert get_proximity_factor(name, name) == 1.0

    def test_matrix_is_symmetric(self):
        for a in NEIGHBORHOOD_ADJACENCY:
            for b in NEIGHBORHOOD_ADJACENCY:
                assert get_proximity_factor(a, b) == get_proximity_factor(b, a), (
                    f"Asymmetric: {a} <-> {b}"
                )

    def test_all_values_in_range(self):
        for a in NEIGHBORHOOD_ADJACENCY:
            for b in NEIGHBORHOOD_ADJACENCY:
                val = get_proximity_factor(a, b)
                assert 0.0 <= val <= 1.0, f"Out of range: {a} -> {b} = {val}"

    def test_all_7_neighborhoods_present(self):
        assert len(NEIGHBORHOOD_ADJACENCY) == 7

    def test_unknown_neighborhood_returns_0(self):
        assert get_proximity_factor("Brooklyn", "Chelsea") == 0.0
