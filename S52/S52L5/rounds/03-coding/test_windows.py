import pytest

from windows import free_slots, merge


@pytest.mark.parametrize("given,want", [
    ([], []),
    ([(60, 120), (100, 180)], [(60, 180)]),
    ([(60, 120), (120, 150)], [(60, 150)]),            # touching windows merge
    ([(0, 600), (100, 200)], [(0, 600)]),              # nested
    ([(300, 300), (10, 20)], [(10, 20)]),              # empty window ignored
])
def test_merge(given, want):
    assert merge(given) == want


def test_free_slots_for_a_canary():
    team_a = [(120, 240), (600, 660)]
    team_b = [(200, 300), (900, 1000)]
    assert free_slots(team_a + team_b, need=180, day_start=360, day_end=1200) == [(360, 600), (660, 900), (1000, 1200)]


def test_windows_outside_the_day_and_no_room():
    assert free_slots([(-60, 30), (1500, 1600)], need=60) == [(30, 1440)]
    assert free_slots([(0, 1440)], need=1) == []
