import pytest

import portion as P


class TestIntervalDict:
    def test_with_single_values(self):
        d = P.IntervalDict()

        # Single value
        d[P.closed(0, 2)] = 0
        assert len(d) == 1
        assert d[2] == 0
        assert d.get(2) == 0
        with pytest.raises(KeyError):
            d[3]
        assert d.get(3) is None

        # Non hashable values
        d = P.IntervalDict()
        d[P.closed(0, 2)] = [0]

    def test_with_intervals(self):
        d = P.IntervalDict([(P.closed(0, 2), 0)])
        assert d[P.open(-P.inf, P.inf)].as_dict() == {P.closed(0, 2): 0}
        assert d[P.closed(0, 2)].as_dict() == {P.closed(0, 2): 0}
        assert d[P.closed(-1, 0)].as_dict() == {P.singleton(0): 0}
        assert d[P.closed(-2, -1)].as_dict() == {}
        assert d.get(P.closed(0, 2)).as_dict() == {P.closed(0, 2): 0}
        assert d.get(P.closed(-2, -1)).as_dict() == {P.closed(-2, -1): None}
        assert d.get(P.closed(-1, 0)).as_dict() == {
            P.closedopen(-1, 0): None,
            P.singleton(0): 0,
        }

        d[P.closed(1, 3)] = 1
        assert d.as_dict() == {P.closedopen(0, 1): 0, P.closed(1, 3): 1}
        assert len(d) == 2
        assert d[0] == 0
        assert d.get(0, -1) == 0
        assert d[1] == 1
        assert d.get(1, -1) == 1
        assert d[3] == 1
        assert d.get(3, -1) == 1
        with pytest.raises(KeyError):
            d[4]
        assert d.get(4, -1) == -1

    def test_set(self):
        # Set values
        d = P.IntervalDict([(P.closed(0, 2), 0)])
        d[3] = 2
        assert d.as_dict() == {P.closed(0, 2): 0, P.singleton(3): 2}
        d[3] = 3
        assert d.as_dict() == {P.closed(0, 2): 0, P.singleton(3): 3}
        d[P.closed(0, 2)] = 1
        assert d.as_dict() == {P.closed(0, 2): 1, P.singleton(3): 3}
        d[P.closed(-1, 1)] = 2
        assert d.as_dict() == {
            P.closed(-1, 1): 2,
            P.openclosed(1, 2): 1,
            P.singleton(3): 3,
        }

        d = P.IntervalDict([(P.closed(0, 2), 0)])
        d[P.closed(-1, 4)] = 1
        assert d.as_dict() == {P.closed(-1, 4): 1}
        d[P.closed(5, 6)] = 1
        assert d.as_dict() == {P.closed(-1, 4) | P.closed(5, 6): 1}

    def test_delete_value(self):
        d = P.IntervalDict([(P.closed(0, 2), 0)])
        del d[1]
        assert d.get(1, None) is None

    def test_delete_missing_value(self):
        d = P.IntervalDict([(P.closed(0, 2), 0)])
        with pytest.raises(KeyError):
            del d[3]

        del d[1]
        with pytest.raises(KeyError):
            d[1]

    def test_delete_interval(self):
        d = P.IntervalDict([(P.closed(0, 2), 0)])
        del d[P.closed(-1, 1)]
        assert d.as_dict() == {P.openclosed(1, 2): 0}

    def test_delete_interval_out_of_bound(self):
        d = P.IntervalDict([(P.closed(0, 2), 0)])
        del d[P.closed(-10, -9)]
        assert d.as_dict() == {P.closed(0, 2): 0}

    def test_delete_empty_interval(self):
        d = P.IntervalDict([(P.closed(0, 2), 0)])
        del d[P.empty()]
        assert d.as_dict() == {P.closed(0, 2): 0}

    def test_setdefault_with_values(self):
        d = P.IntervalDict([(P.closed(0, 2), 0)])
        assert d.setdefault(-1, default=0) == 0
        assert d[-1] == 0
        assert d.setdefault(0, default=1) == 0
        assert d[0] == 0

    def test_setdefault_with_intervals(self):
        d = P.IntervalDict([(P.closed(0, 2), 0)])
        t = d.setdefault(P.closed(-2, -1), -1)
        assert t.as_dict() == {P.closed(-2, -1): -1}
        assert d.as_dict() == {P.closed(-2, -1): -1, P.closed(0, 2): 0}

        d = P.IntervalDict([(P.closed(0, 2), 0)])
        t = d.setdefault(P.closed(-1, 1), 2)
        assert t.as_dict() == {P.closedopen(-1, 0): 2, P.closed(0, 1): 0}
        assert d.as_dict() == {P.closedopen(-1, 0): 2, P.closed(0, 2): 0}

    def test_iterators(self):
        d = P.IntervalDict(
            [(P.closedopen(0, 1), 0), (P.closedopen(1, 3), 1), (P.singleton(3), 2)]
        )

        assert set(d.keys()) == {P.closedopen(0, 1), P.closedopen(1, 3), P.singleton(3)}
        assert d.domain() == P.closed(0, 3)
        assert set(d.values()) == {0, 1, 2}
        assert set(d.items()) == {
            (P.closedopen(0, 1), 0),
            (P.closedopen(1, 3), 1),
            (P.singleton(3), 2),
        }
        assert set(d) == set(d.keys())

    def test_iterators_on_empty(self):
        assert len(P.IntervalDict().values()) == 0
        assert len(P.IntervalDict().as_dict()) == 0
        assert len(P.IntervalDict().keys()) == 0
        assert P.IntervalDict().domain() == P.empty()

    def test_views(self):
        d = P.IntervalDict({P.closed(0, 2): 3, P.closed(3, 4): 2})

        k, v, i = d.keys(), d.values(), d.items()
        assert len(k) == len(v) == len(i) == len(d)
        assert list(k) == [P.closed(0, 2), P.closed(3, 4)]
        assert list(v) == [3, 2]
        assert list(i) == [(P.closed(0, 2), 3), (P.closed(3, 4), 2)]

        d[5] = 4
        assert list(k) == list(d.keys())
        assert list(v) == list(d.values())
        assert list(i) == list(d.items())

    def test_issue_39(self):
        # https://github.com/AlexandreDecan/portion/issues/39
        d = P.IntervalDict({P.open(2, 3): 1, P.singleton(2): 2})
        assert list(d) == list([P.singleton(2), P.open(2, 3)])

    def test_combine_empty(self):
        def add(x, y):
            return x + y

        assert P.IntervalDict().combine(P.IntervalDict(), add) == P.IntervalDict()

        d = P.IntervalDict([(P.closed(0, 3), 0)])
        assert P.IntervalDict().combine(d, add) == d
        assert d.combine(P.IntervalDict(), add) == d

    def test_combine_nonempty(self):
        def add(x, y):
            return x + y

        d1 = P.IntervalDict([(P.closed(1, 3) | P.closed(5, 7), 1)])
        d2 = P.IntervalDict([(P.closed(2, 4) | P.closed(6, 8), 2)])
        assert d1.combine(d2, add) == d2.combine(d1, add)
        assert d1.combine(d2, add) == P.IntervalDict(
            [
                (P.closedopen(1, 2) | P.closedopen(5, 6), 1),
                (P.closed(2, 3) | P.closed(6, 7), 3),
                (P.openclosed(3, 4) | P.openclosed(7, 8), 2),
            ]
        )

        d1 = P.IntervalDict({P.closed(0, 1): 2, P.closed(3, 4): 2})
        d2 = P.IntervalDict({P.closed(1, 3): 3, P.closed(4, 5): 1})
        assert d1.combine(d2, add) == d2.combine(d1, add)
        assert d1.combine(d2, add) == P.IntervalDict(
            {
                P.closedopen(0, 1): 2,
                P.singleton(1): 5,
                P.open(1, 3): 3,
                P.singleton(3): 5,
                P.open(3, 4): 2,
                P.singleton(4): 3,
                P.openclosed(4, 5): 1,
            }
        )

    def test_combine_shared_endpoint_sweep(self):
        combine_values = lambda x, y: (x, y)

        # The next interval on the left includes the endpoint where the
        # current left interval is open, while the right interval is closed.
        left = P.IntervalDict(
            [
                (P.closedopen(0, 1), "left-1"),
                (P.closed(1, 2), "left-2"),
            ]
        )
        right = P.IntervalDict([(P.closed(0, 1), "right")])
        assert left.combine(right, combine_values) == P.IntervalDict(
            [
                (P.closedopen(0, 1), ("left-1", "right")),
                (P.singleton(1), ("left-2", "right")),
                (P.openclosed(1, 2), "left-2"),
            ]
        )

        # Also cover the symmetric case where the right interval ends open.
        left = P.IntervalDict([(P.closed(0, 1), "left")])
        right = P.IntervalDict(
            [
                (P.closedopen(0, 1), "right-1"),
                (P.closed(1, 2), "right-2"),
            ]
        )
        assert left.combine(right, combine_values) == P.IntervalDict(
            [
                (P.closedopen(0, 1), ("left", "right-1")),
                (P.singleton(1), ("left", "right-2")),
                (P.openclosed(1, 2), "right-2"),
            ]
        )

    def test_combine_equal_open_upper_bounds(self):
        left = P.IntervalDict([(P.open(0, 2), "left-1"), (P.closed(2, 3), "left-2")])
        right = P.IntervalDict([(P.open(1, 2), "right-1"), (P.closed(2, 4), "right-2")])

        assert left.combine(right, lambda x, y: (x, y)) == P.IntervalDict(
            [
                (P.openclosed(0, 1), "left-1"),
                (P.open(1, 2), ("left-1", "right-1")),
                (P.closed(2, 3), ("left-2", "right-2")),
                (P.openclosed(3, 4), "right-2"),
            ]
        )

    def test_combine_equal_closed_upper_bounds(self):
        left = P.IntervalDict([(P.closed(0, 2), "left-1"), (P.open(2, 3), "left-2")])
        right = P.IntervalDict([(P.closed(1, 2), "right-1"), (P.open(2, 4), "right-2")])

        assert left.combine(right, lambda x, y: (x, y)) == P.IntervalDict(
            [
                (P.closedopen(0, 1), "left-1"),
                (P.closed(1, 2), ("left-1", "right-1")),
                (P.open(2, 3), ("left-2", "right-2")),
                (P.closedopen(3, 4), "right-2"),
            ]
        )

    def test_combine_one_interval_over_many(self):
        left = P.IntervalDict([(P.closed(0, 10), "left")])
        right = P.IntervalDict(
            [
                (P.closed(1, 2), "first"),
                (P.closed(4, 5), "second"),
                (P.closed(8, 9), "third"),
            ]
        )

        assert left.combine(right, lambda x, y: (x, y)) == P.IntervalDict(
            [
                (P.closedopen(0, 1), "left"),
                (P.closed(1, 2), ("left", "first")),
                (P.open(2, 4), "left"),
                (P.closed(4, 5), ("left", "second")),
                (P.open(5, 8), "left"),
                (P.closed(8, 9), ("left", "third")),
                (P.openclosed(9, 10), "left"),
            ]
        )

    def test_combine_non_atomic_interval_with_interior_piece(self):
        # A non-atomic interval key merged with a singleton that fills its
        # interior gap must not lose the singleton when combined.
        left = P.IntervalDict(
            [
                (P.closedopen(3, 4) | P.openclosed(4, 5), "sides"),
                (P.singleton(4), "middle"),
            ]
        )
        right = P.IntervalDict([(P.open(3, 5), "right")])

        assert left.combine(right, lambda x, y: (x, y)) == P.IntervalDict(
            [
                (P.singleton(3) | P.singleton(5), "sides"),
                (P.open(3, 4) | P.open(4, 5), ("sides", "right")),
                (P.singleton(4), ("middle", "right")),
            ]
        )
        # Mirrored: non-atomic key on the right, singleton on the left.
        assert right.combine(left, lambda x, y: (x, y)) == P.IntervalDict(
            [
                (P.singleton(3) | P.singleton(5), "sides"),
                (P.open(3, 4) | P.open(4, 5), ("right", "sides")),
                (P.singleton(4), ("right", "middle")),
            ]
        )

    def test_combine_missing(self):
        def how(x, y):
            return x, y

        d1 = P.IntervalDict([(P.closed(1, 3), 1)])
        d2 = P.IntervalDict([(P.closed(2, 4), 2)])
        assert d1.combine(d2, how=how, missing=None) == P.IntervalDict(
            [
                (P.closedopen(1, 2), (1, None)),
                (P.closed(2, 3), (1, 2)),
                (P.openclosed(3, 4), (None, 2)),
            ]
        )

        assert d2.combine(d1, how=how, missing=None) == P.IntervalDict(
            [
                (P.closedopen(1, 2), (None, 1)),
                (P.closed(2, 3), (2, 1)),
                (P.openclosed(3, 4), (2, None)),
            ]
        )

        def add(x, y):
            return x + y

        assert d2.combine(d1, how=add, missing=3) == P.IntervalDict(
            [(P.closedopen(1, 2), 4), (P.closed(2, 3), 3), (P.openclosed(3, 4), 5)]
        )

    def test_combine_pass_interval(self):
        def how(x, y, z):
            return x, y, z

        d1 = P.IntervalDict([(P.closed(1, 3), 1)])
        d2 = P.IntervalDict([(P.closed(2, 4), 2)])

        assert d1.combine(d2, how, pass_interval=True) == P.IntervalDict(
            [
                (P.closedopen(1, 2), 1),
                (P.closed(2, 3), (1, 2, P.closed(2, 3))),
                (P.openclosed(3, 4), 2),
            ]
        )

    def test_combine_pass_interval_non_atomic_keys(self):
        # With non-atomic keys on both sides, `how` must be invoked once per
        # pair of intersecting keys, with the (non-atomic) intersection.
        calls = []

        def how(x, y, i):
            calls.append((x, y, i))
            return i

        key = P.closed(0, 1) | P.closed(2, 3)
        d1 = P.IntervalDict([(key, 1)])
        d2 = P.IntervalDict([(key, 2)])

        assert d1.combine(d2, how, pass_interval=True) == P.IntervalDict([(key, key)])
        assert calls == [(1, 2, key)]

    def test_combine_pass_interval_non_atomic_spanning_keys(self):
        # A non-atomic key spanning another key's gap must still lead to a
        # single `how` call per intersecting key pair, with the union.
        calls = []

        def how(x, y, i):
            calls.append((x, y, i))
            return i

        d1 = P.IntervalDict([(P.closed(0, 1) | P.closed(2, 3), 1)])
        d2 = P.IntervalDict([(P.closed(0, 3), 2)])

        union = P.closed(0, 1) | P.closed(2, 3)
        assert d1.combine(d2, how, pass_interval=True) == P.IntervalDict(
            [(union, union), (P.open(1, 2), 2)]
        )
        assert calls == [(1, 2, union)]

    def test_containment(self):
        d = P.IntervalDict([(P.closed(0, 3), 0)])
        assert 0 in d
        assert -1 not in d
        assert P.closed(-2, -1) not in d
        assert P.closed(1, 2) in d
        assert P.closed(1, 4) not in d

    def test_or_ior(self):
        # https://github.com/AlexandreDecan/portion/issues/37
        d1 = P.IntervalDict({P.closed(0, 1): 1, P.closed(3, 4): 2})
        d2 = P.IntervalDict({P.closed(0.5, 2): 3})

        assert d1 | d2 == P.IntervalDict(
            {P.closedopen(0, 0.5): 1, P.closed(0.5, 2): 3, P.closed(3, 4): 2}
        )
        assert d1 == P.IntervalDict({P.closed(0, 1): 1, P.closed(3, 4): 2})
        assert d2 == P.IntervalDict({P.closed(0.5, 2): 3})

        d1 |= d2
        assert d1 == P.IntervalDict(
            {P.closedopen(0, 0.5): 1, P.closed(0.5, 2): 3, P.closed(3, 4): 2}
        )
        assert d2 == P.IntervalDict({P.closed(0.5, 2): 3})

    def test_repr(self):
        d = P.IntervalDict([(P.closed(0, 3), 0)])
        assert repr(d) == "{" + repr(P.closed(0, 3)) + ": 0}"

    def test_pop_value(self):
        d = P.IntervalDict([(P.closed(0, 3), 0)])
        t = d.pop(2)
        assert t == 0
        assert d.get(2, None) is None

    def test_pop_missing_value(self):
        d = P.IntervalDict([(P.closed(0, 3), 0)])
        with pytest.raises(KeyError):
            d.pop(4)

    def test_pop_missing_with_default(self):
        d = P.IntervalDict([(P.closed(0, 3), 0)])
        assert d.pop(0, default=1) == 0
        assert d.pop(4, default=1) == 1

        assert d.pop(1, default=None) == 0
        assert d.pop(5, default=None) == None

    def test_pop_interval(self):
        d = P.IntervalDict([(P.closed(0, 3), 0)])
        t = d.pop(P.closed(0, 1))
        assert t.as_dict() == {P.closed(0, 1): 0}
        assert d.as_dict() == {P.openclosed(1, 3): 0}

        t = d.pop(P.closed(0, 2), 1)
        assert t.as_dict() == {P.closed(0, 1): 1, P.openclosed(1, 2): 0}
        assert d.as_dict() == {P.openclosed(2, 3): 0}

    def test_popitem(self):
        d = P.IntervalDict([(P.closed(0, 3), 0)])
        t = d.popitem()
        assert t == (P.closed(0, 3), 0)
        assert len(d) == 0

    def test_popitem_with_empty(self):
        with pytest.raises(KeyError):
            P.IntervalDict().popitem()

    def test_clear(self):
        d = P.IntervalDict([(P.closed(0, 3), 0)])
        d.clear()
        assert d == P.IntervalDict()
        d.clear()
        assert d == P.IntervalDict()

    def test_find(self):
        d = P.IntervalDict([(P.closed(0, 3), 0)])
        assert d.find(-1) == P.empty()
        assert d.find(0) == P.closed(0, 3)

    def test_find_on_unions(self):
        d = P.IntervalDict(
            [(P.closed(0, 2), 0), (P.closed(3, 5), 0), (P.closed(7, 9), 1)]
        )
        assert d.find(1) == P.closed(7, 9)
        assert d.find(0) == P.closed(0, 2) | P.closed(3, 5)

    def test_copy(self):
        d = P.IntervalDict([(P.closed(0, 3), 0)])
        assert d.copy() == d
        assert d.copy() is not d

    def test_copy_and_update(self):
        d = P.IntervalDict({P.closed(0, 2): 0, P.closed(4, 5): 1})
        assert d == P.IntervalDict([(P.closed(0, 2), 0), (P.closed(4, 5), 1)])

        a, b = d.copy(), d.copy()
        a.update({P.closed(-1, 1): 2})
        b.update([[P.closed(-1, 1), 2]])
        assert a != d
        assert a == b
        assert a != 1
        assert a.as_dict() == {
            P.closed(-1, 1): 2,
            P.openclosed(1, 2): 0,
            P.closed(4, 5): 1,
        }

        assert P.IntervalDict([(0, 0), (1, 1)]) == P.IntervalDict([(1, 1), (0, 0)])

    def test_update_with_intervaldict(self):
        d = P.IntervalDict()
        d2 = P.IntervalDict()

        d[1] = "c"
        d2[1] = "a"
        d2[2] = "b"

        d.update(d2)
        assert d[1] == "a"
        assert d[2] == "b"
        assert len(d) == 2

    def test_update_with_mapping(self):
        d = P.IntervalDict()
        d2 = {1: "a", 2: "b"}

        d.update(d2)
        assert d[1] == "a"
        assert d[2] == "b"
        assert len(d) == 2

    def test_update_with_iterable(self):
        d = P.IntervalDict()
        d2 = {1: "a", 2: "b"}

        d.update(d2.items())
        assert d[1] == "a"
        assert d[2] == "b"
        assert len(d) == 2

    def test_update_with_non_hashable_values(self):
        d = P.IntervalDict()
        d2 = {1: [1], 2: [2]}

        d.update(d2)
        assert d[1] == [1]
        assert d[2] == [2]
        assert len(d) == 2

    def test_update_with_itself(self):
        d = P.IntervalDict({P.closed(0, 1): 1, P.closed(3, 4): 2, P.closed(6, 7): 1})
        expected = d.copy()

        d.update(d)
        assert d == expected

        d |= d
        assert d == expected

    def test_update_with_empty(self):
        d = P.IntervalDict({P.closed(0, 1): 1})

        d.update([])
        d.update({})
        d.update([(P.empty(), 2)])
        assert d.as_dict() == {P.closed(0, 1): 1}

        d.update([(P.closed(0, 1), 1), (P.empty(), 2), (P.closed(2, 3), 1)])
        assert d.as_dict() == {P.closed(0, 1) | P.closed(2, 3): 1}

    def test_update_last_value_wins_with_overlapping_intervals(self):
        # Same value before and after an overlapping interval with another value
        items = [(P.closed(0, 5), 1), (P.closed(3, 8), 2), (P.closed(6, 10), 1)]
        expected = {P.closedopen(0, 3) | P.closed(6, 10): 1, P.closedopen(3, 6): 2}

        d = P.IntervalDict()
        d.update(items)
        assert d.as_dict() == expected

        # Dict preserves insertion order, hence the same holds for mappings
        d = P.IntervalDict()
        d.update(dict(items))
        assert d.as_dict() == expected

        assert P.IntervalDict(items).as_dict() == expected
        assert (P.IntervalDict() | dict(items)).as_dict() == expected

        # And the order of the items matters
        d = P.IntervalDict()
        d.update(items[::-1])
        assert d.as_dict() == {
            P.closed(0, 5) | P.openclosed(8, 10): 1,
            P.openclosed(5, 8): 2,
        }

    def test_update_last_value_wins_with_nested_intervals(self):
        # Later interval fully covers earlier ones sharing the same value
        d = P.IntervalDict()
        d.update([(P.closed(2, 3), 2), (P.closed(0, 10), 1), (P.closed(4, 5), 2)])
        assert d.as_dict() == {
            P.closedopen(0, 4) | P.openclosed(5, 10): 1,
            P.closed(4, 5): 2,
        }

        # Later interval is fully covered by earlier ones
        d = P.IntervalDict()
        d.update([(P.closed(0, 10), 1), (P.closed(2, 8), 2), (P.closed(4, 6), 1)])
        assert d.as_dict() == {
            P.closedopen(0, 2) | P.closed(4, 6) | P.openclosed(8, 10): 1,
            P.closedopen(2, 4) | P.openclosed(6, 8): 2,
        }

    def test_update_last_value_wins_with_single_values(self):
        items = [(1, "a"), (1, "b"), (1, "a"), (2, "b"), (2, "a")]

        d = P.IntervalDict()
        d.update(items)
        assert d[1] == "a"
        assert d[2] == "a"

        d2 = {}
        d2.update(items)
        assert d.domain() == P.singleton(1) | P.singleton(2)
        for key, value in d2.items():
            assert d[key] == value

    def test_update_last_value_wins_with_non_hashable_values(self):
        d = P.IntervalDict()
        d.update([(P.closed(0, 5), [1]), (P.closed(3, 8), [2]), (P.closed(6, 10), [1])])
        assert d.as_dict() == {
            P.closedopen(0, 3) | P.closed(6, 10): [1],
            P.closedopen(3, 6): [2],
        }

    def test_update_last_value_wins_with_mixed_values(self):
        # Non-hashable value first, then hashable value overriding it
        d = P.IntervalDict()
        d.update([(P.closed(0, 5), [2]), (P.closed(3, 8), 1)])
        assert d.as_dict() == {P.closedopen(0, 3): [2], P.closed(3, 8): 1}

        # Hashable value first, then non-hashable value overriding it
        d = P.IntervalDict()
        d.update([(P.closed(0, 5), 1), (P.closed(3, 8), [2])])
        assert d.as_dict() == {P.closedopen(0, 3): 1, P.closed(3, 8): [2]}

        # Alternating hashable and non-hashable values
        d = P.IntervalDict()
        d.update([(P.closed(0, 4), 1), (P.closed(2, 6), [1]), (P.closed(4, 8), 1)])
        assert d.as_dict() == {
            P.closedopen(0, 2) | P.closed(4, 8): 1,
            P.closedopen(2, 4): [1],
        }

    def test_update_last_value_wins_with_existing_content(self):
        d = P.IntervalDict({P.closed(0, 10): 0})
        d.update([(P.closed(2, 6), 1), (P.closed(4, 8), 2), (P.closed(6, 9), 1)])
        assert d.as_dict() == {
            P.closedopen(0, 2) | P.openclosed(9, 10): 0,
            P.closedopen(2, 4) | P.closed(6, 9): 1,
            P.closedopen(4, 6): 2,
        }

    @pytest.mark.parametrize(
        "items, expected",
        [
            pytest.param(
                [(P.closed(0, 2), 1), (P.closed(0, 2), 2), (P.closed(0, 2), 1)],
                {P.closed(0, 2): 1},
                id="same-interval-repeated",
            ),
            pytest.param(
                [(P.closed(1, 2), 1), (P.closed(0, 3), 2)],
                {P.closed(0, 3): 2},
                id="fully-covered-by-later",
            ),
            pytest.param(
                [(P.closed(0, 4), 1), (P.open(2, 6), 2)],
                {P.closed(0, 2): 1, P.open(2, 6): 2},
                id="same-bound-with-different-openness",
            ),
            pytest.param(
                [(P.closedopen(0, 2), 1), (P.closedopen(2, 4), 2), (P.closed(1, 3), 1)],
                {P.closed(0, 3): 1, P.open(3, 4): 2},
                id="touching-intervals",
            ),
            pytest.param(
                [(P.closed(0, 4), 1), (2, 2), (P.closed(3, 5), 3)],
                {
                    P.closedopen(0, 2) | P.open(2, 3): 1,
                    P.singleton(2): 2,
                    P.closed(3, 5): 3,
                },
                id="single-value-between-intervals",
            ),
            pytest.param(
                [
                    (P.openclosed(-P.inf, 5), 1),
                    (P.closedopen(3, P.inf), 2),
                    (P.open(4, P.inf), 1),
                ],
                {P.open(-P.inf, 3) | P.open(4, P.inf): 1, P.closed(3, 4): 2},
                id="unbounded-intervals",
            ),
            pytest.param(
                [(P.closed(0, 3), [1]), (P.closed(2, 5), 1), (P.closed(4, 7), [1])],
                {
                    P.closedopen(0, 2) | P.closed(4, 7): [1],
                    P.closedopen(2, 4): 1,
                },
                id="non-hashable-values-around-hashable-value",
            ),
        ],
    )
    def test_update_last_value_wins(self, items, expected):
        d = P.IntervalDict()
        d.update(items)
        assert d.as_dict() == expected

        assert P.IntervalDict(items).as_dict() == expected

    def test_as_dict(self):
        content = {
            P.closed(1, 2) | P.closed(4, 5): 1,
            P.open(7, 8) | P.closed(10, 12): 2,
        }
        d = P.IntervalDict(content)

        assert d.as_dict() == content
        assert d.as_dict(atomic=False) == content
        assert d.as_dict(atomic=True) == {
            P.closed(1, 2): 1,
            P.closed(4, 5): 1,
            P.open(7, 8): 2,
            P.closed(10, 12): 2,
        }

    @pytest.mark.parametrize("size", [10, 100, 1000])
    def test_init_repeating_values(self, benchmark, size):
        tuples = [(P.closed(i, i + 1), i % 2) for i in range(size)]
        benchmark(P.IntervalDict, tuples)

    def test_indexed_queries_preserve_disjoint_keys(self):
        d = P.IntervalDict((P.closedopen(i, i + 1), i) for i in range(40))
        d[P.closed(50, 51) | P.closed(100, 101)] = "separated"
        assert d[P.singleton(100)].as_dict() == {P.singleton(100): "separated"}
        # Inserting below the last endpoint breaks monotonic upper bounds.
        d[P.singleton(60)] = "point"
        d[P.open(60, 61)] = "open"

        assert d[100] == "separated"
        assert d[60] == "point"
        assert d[60.5] == "open"
        assert d.get(61) is None
        assert d.get(-10) is None
        query = P.closed(50, 51) | P.closed(100, 101)
        assert list(d[query].items()) == [(query, "separated")]
        assert d[P.closed(40, 49)].as_dict() == {}
        assert d[P.open(60, 61)].as_dict() == {P.open(60, 61): "open"}
        assert d[P.empty()].as_dict() == {}

        # Changing an earlier fragment must update the parent of later fragments.
        d[P.closed(50, 51)] = "replaced"
        assert d[100] == "separated"
        assert d[50] == "replaced"
        d[P.closed(102, 103)] = "separated"
        assert d[103] == "separated"
        del d[P.closed(100, 101)]
        assert d.get(100) is None
        assert d[102] == "separated"

    @pytest.mark.parametrize("view", ["keys", "items", "values"])
    def test_indexed_live_views_and_shallow_copy(self, view):
        import copy
        import pickle

        d = P.IntervalDict((P.singleton(i), i) for i in range(40))
        key = P.singleton(-1) | P.singleton(100)
        d[key] = "separated"
        assert d[P.singleton(35)].as_dict() == {P.singleton(35): 35}
        assert d[100] == "separated"
        alias = copy.copy(d)
        duplicate = d.copy()
        restored = pickle.loads(pickle.dumps(d))
        for candidate in (alias, duplicate, restored):
            assert candidate[P.singleton(35)].as_dict() == {P.singleton(35): 35}
            assert candidate[100] == "separated"

        # The sorted views are live and allow deletion. A following insertion
        # restores the previous length, but must not restore a stale index.
        del getattr(alias, view)()[0]
        d[101] = "new"
        assert d.get(100) is None
        assert alias[101] == "new"
        assert duplicate[100] == restored[100] == "separated"
        duplicate.clear()
        assert duplicate.get(100) is None
        assert restored.popitem() == (P.singleton(39), 39)
        assert restored.get(39) is None
        assert restored[100] == "separated"

    def test_indexed_narrow_query_does_not_intersect_unrelated_intervals(
        self, monkeypatch
    ):
        d = P.IntervalDict((P.closedopen(i, i + 1), i) for i in range(200))
        query = P.closedopen(170, 171)
        assert d[query].as_dict() == {query: 170}
        original = P.Interval.__and__
        calls = 0

        def counted(left, right):
            nonlocal calls
            calls += 1
            return original(left, right)

        monkeypatch.setattr(P.Interval, "__and__", counted)
        assert d[query].as_dict() == {query: 170}
        assert calls <= 3

    @pytest.mark.parametrize("size", [10, 100, 1000])
    @pytest.mark.parametrize("position", ["below", "middle", "last", "above"])
    def test_get_by_position(self, benchmark, size, position):
        d = P.IntervalDict((P.closedopen(i, i + 1), i) for i in range(size))
        start = {"below": -2, "middle": size // 2, "last": size - 1, "above": size + 2}[
            position
        ]
        query = P.closedopen(start, start + 1)
        benchmark(d.get, query)

    def test_indexed_keys_that_overlap_after_values_mutate(self):
        # Changing mutable values can make two previously distinct groups
        # compare equal. This already permits overlapping keys on assignment.
        # Lookups must preserve the original precedence in that case.
        a, b = [0], [1]
        d = P.IntervalDict(
            [(P.singleton(i), i) for i in range(-100, -50)]
            + [(P.closed(0, 2), a), (P.closed(4, 6), b)]
        )
        assert d[1] is a
        b[0] = 0
        d[P.closed(8, 19)] = a
        b[0] = 1
        assert d[10] is a
        assert d[P.closed(10, 11)][10] is b

    def test_indexed_equal_key_overwrite_does_not_duplicate_upper_index(self):
        a, b = [0], [1]
        d = P.IntervalDict(
            [(P.singleton(i), i) for i in range(-100, -50)]
            + [(P.singleton(0) | P.singleton(200), a), (P.singleton(100), b)]
        )
        assert d[200] is a
        b[0] = 0
        # Both groups now produce precisely the same replacement key.
        d[P.closed(0, 200)] = a
        del d[P.closed(0, 200)]
        assert d.get(100, "missing") == "missing"

    def test_indexed_mixed_discrete_groups(self):
        class I(P.AbstractDiscreteInterval):
            _step = 1

        discrete = P.create_api(I)
        d = P.IntervalDict((P.singleton(i), i) for i in range(-100, -50))
        assert d[-51] == -51
        d[discrete.singleton(0)] = "a"
        d[P.closed(0.25, 0.75)] = "b"
        assert d[0.5] == "b"
        d[discrete.singleton(1)] = "a"
        assert d[0.5] == "a"

    def test_indexed_many_query_fragments(self):
        d = P.IntervalDict((P.closed(i * 100, i * 100 + 1), i) for i in range(64))
        q = P.Interval(*(P.singleton(i * 3) for i in range(3000)))
        expected = {key & q: value for key, value in d.items() if key.overlaps(q)}
        assert d[q].as_dict() == expected

    def test_cold_scalar_hit_in_early_group_does_not_build_index(self, monkeypatch):
        d = P.IntervalDict((P.singleton(i), i) for i in range(64))
        d[P.singleton(100)] = 1  # A separated fragment in the second group.

        def unexpected_index_build(self):
            pytest.fail("an early scalar lookup should not build the upper index")

        monkeypatch.setattr(P.IntervalDict, "_bounds", unexpected_index_build)
        assert d[100] == 1
        assert d.get(0.5) is None

    def test_scalar_scan_checks_custom_group_only_once(self):
        class Observed(P.Interval):
            calls = 0

            def __contains__(self, item):
                if not isinstance(item, P.Interval):
                    type(self).calls += 1
                return super().__contains__(item)

        d = P.IntervalDict((P.singleton(i), i) for i in range(1, 40))
        d[Observed.from_atomic(P.CLOSED, 0, 0, P.CLOSED)] = 0
        Observed.calls = 0
        assert d[39] == 39
        assert Observed.calls == 1
