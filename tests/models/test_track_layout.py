import pytest
from pydantic import BaseModel

from horseracing_sim.models.track_layout import TrackLayout, Chute


class MockCourseEvent(BaseModel):
    id: int
    trigger_at: int

    def model_copy(self, *, update=None, deep=False):
        return super().model_copy(update=update, deep=deep)


@pytest.fixture
def make_event():
    def _make_event(event_id: int, trigger_at: int):
        return MockCourseEvent(id=event_id, trigger_at=trigger_at)

    return _make_event


@pytest.fixture
def loop_layout(make_event):
    return TrackLayout(
        type="loop",
        width=10.0,
        length=1000,
        events=[
            make_event(1, 0),
            make_event(2, 200),
            make_event(3, 500),
            make_event(4, 800),
            make_event(5, 1000),
        ],
    )


@pytest.fixture
def linear_layout(make_event):
    return TrackLayout(
        type="linear",
        width=10.0,
        length=1000,
        events=[
            make_event(1, 0),
            make_event(2, 200),
            make_event(3, 500),
            make_event(4, 800),
            make_event(5, 1000),
        ],
    )


def event_data(events):
    return [(event.id, event.trigger_at) for event in events]


# ------------------------------------------------------------------
# TrackLayout initialization
# ------------------------------------------------------------------


class TestTrackLayoutInitialization:

    def test_valid_layout(self, make_event):
        layout = TrackLayout(
            type="loop",
            width=10.0,
            length=1000,
            events=[make_event(1, 0)],
        )

        assert layout.type == "loop"
        assert layout.width == 10.0
        assert layout.length == 1000
        assert len(layout.events) == 1

    @pytest.mark.parametrize("layout_type", ["loop", "linear"])
    def test_accepts_valid_layout_types(self, layout_type):
        layout = TrackLayout(
            type=layout_type,
            width=10.0,
            length=1000,
            events=[],
        )

        assert layout.type == layout_type

    def test_rejects_invalid_layout_type(self):
        with pytest.raises(
                ValueError,
                match="Invalid layout type",
        ):
            TrackLayout(
                type="circular",
                width=10.0,
                length=1000,
                events=[],
            )

    @pytest.mark.parametrize("width", [0, -1, -10.5])
    def test_rejects_non_positive_width(self, width):
        with pytest.raises(
                ValueError,
                match="Width must be positive",
        ):
            TrackLayout(
                type="loop",
                width=width,
                length=1000,
                events=[],
            )

    @pytest.mark.parametrize("length", [0, -1, -100])
    def test_rejects_non_positive_length(self, length):
        with pytest.raises(
                ValueError,
                match="Length must be positive",
        ):
            TrackLayout(
                type="loop",
                width=10.0,
                length=length,
                events=[],
            )

    def test_rejects_event_before_track_start(self, make_event):
        with pytest.raises(
                ValueError,
                match="All events must be within the track's length",
        ):
            TrackLayout(
                type="loop",
                width=10.0,
                length=1000,
                events=[make_event(1, -1)],
            )

    def test_rejects_event_after_track_end(self, make_event):
        with pytest.raises(
                ValueError,
                match="All events must be within the track's length",
        ):
            TrackLayout(
                type="loop",
                width=10.0,
                length=1000,
                events=[make_event(1, 1001)],
            )

    def test_accepts_events_at_track_boundaries(self, make_event):
        layout = TrackLayout(
            type="loop",
            width=10.0,
            length=1000,
            events=[
                make_event(1, 0),
                make_event(2, 1000),
            ],
        )

        assert len(layout.events) == 2

    def test_sorts_events_by_trigger_at_then_id(self, make_event):
        layout = TrackLayout(
            type="linear",
            width=10.0,
            length=1000,
            events=[
                make_event(3, 200),
                make_event(2, 100),
                make_event(1, 200),
            ],
        )

        assert event_data(layout.events) == [
            (2, 100),
            (1, 200),
            (3, 200),
        ]

    def test_layout_is_frozen(self, loop_layout):
        with pytest.raises(AttributeError):
            loop_layout.width = 20.0

    def test_events_list_is_sorted_without_mutating_input(self, make_event):
        original = [
            make_event(2, 200),
            make_event(1, 100),
        ]

        TrackLayout(
            type="loop",
            width=10.0,
            length=1000,
            events=original,
        )

        assert event_data(original) == [
            (2, 200),
            (1, 100),
        ]


# ------------------------------------------------------------------
# Loop event generation
# ------------------------------------------------------------------


class TestBuildEventsForLoop:

    def test_returns_empty_list_without_events(self):
        layout = TrackLayout(
            type="loop",
            width=10.0,
            length=1000,
            events=[],
        )

        assert layout.events_until(500) == []

    def test_generates_events_for_single_lap(self, loop_layout):
        events = loop_layout.events_until(600)

        assert event_data(events) == [
            (3, 100),
            (2, 400),
            (1, 600)
        ]

    def test_generates_events_for_multiple_laps(self, loop_layout):
        events = loop_layout.events_until(1500)

        assert event_data(events) == [
            (2, 300),
            (4, 700),
            (3, 1000),
            (2, 1300),
            (1, 1500)
        ]

    def test_does_not_include_events_at_or_after_distance(
            self,
            loop_layout,
    ):
        events = loop_layout.events_until(500)

        assert event_data(events) == [
            (2, 300),
            (1, 500)
        ]

    def test_includes_start_event_at_total_distance(self, loop_layout):
        events = loop_layout.events_until(600)

        assert any(
            event.id == 1 and event.trigger_at == 600
            for event in events
        )

    def test_does_not_include_last_event_in_regular_loop_generation(
            self,
            loop_layout,
    ):
        events = loop_layout.events_until(900)

        assert all(event.id != 5 for event in events)

    def test_events_are_sorted_by_trigger_at_then_id(self, loop_layout):
        events = loop_layout.events_until(1500)

        assert event_data(events) == sorted(
            event_data(events),
            key=lambda item: (item[1], item[0]),
        )

    def test_does_not_mutate_original_events(self, loop_layout):
        original = event_data(loop_layout.events)

        loop_layout.events_until(1500)

        assert event_data(loop_layout.events) == original


# ------------------------------------------------------------------
# Linear event generation
# ------------------------------------------------------------------


class TestBuildEventsForLinear:

    def test_returns_empty_list_without_events(self):
        layout = TrackLayout(
            type="linear",
            width=10.0,
            length=1000,
            events=[],
        )

        assert layout.events_until(500) == []

    def test_generates_events_for_linear_track(self, linear_layout):
        events = linear_layout.events_until(600)

        assert event_data(events) == [
            (3, 100),
            (2, 400),
            (1, 600),
        ]

    def test_includes_event_at_stop_distance(self, linear_layout):
        events = linear_layout.events_until(800)

        assert (4, 0) in event_data(events)

    def test_excludes_events_after_stop_distance(self, linear_layout):
        events = linear_layout.events_until(600)

        assert all(event.id != 4 for event in events)
        assert all(event.id != 5 for event in events)

    def test_includes_start_event_at_total_distance(self, linear_layout):
        events = linear_layout.events_until(500)

        assert (1, 500) in event_data(events)

    def test_events_are_sorted(self, linear_layout):
        events = linear_layout.events_until(800)

        assert event_data(events) == sorted(
            event_data(events),
            key=lambda item: (item[1], item[0]),
        )

    def test_does_not_mutate_original_events(self, linear_layout):
        original = event_data(linear_layout.events)

        linear_layout.events_until(800)

        assert event_data(linear_layout.events) == original


# ------------------------------------------------------------------
# Chute initialization
# ------------------------------------------------------------------


class TestChuteInitialization:

    def test_valid_chute(self, make_event):
        chute = Chute(
            from_dist=500,
            length=200,
            events=[
                make_event(1, 100),
                make_event(2, 150),
            ],
        )

        assert chute.from_dist == 500
        assert chute.length == 200
        assert len(chute.events) == 2

    def test_accepts_zero_from_dist(self):
        chute = Chute(
            from_dist=0,
            length=200,
            events=[],
        )

        assert chute.from_dist == 0

    @pytest.mark.parametrize("from_dist", [-1, -100])
    def test_rejects_negative_from_dist(self, from_dist):
        with pytest.raises(
                ValueError,
                match="from_dist cannot be negative",
        ):
            Chute(
                from_dist=from_dist,
                length=200,
                events=[],
            )

    @pytest.mark.parametrize("length", [0, -1, -100])
    def test_rejects_non_positive_length(self, length):
        with pytest.raises(
                ValueError,
                match="Length must be positive",
        ):
            Chute(
                from_dist=0,
                length=length,
                events=[],
            )

    def test_rejects_event_before_chute_start(self, make_event):
        with pytest.raises(
                ValueError,
                match="Chute events must be within the chute's length",
        ):
            Chute(
                from_dist=100,
                length=200,
                events=[make_event(1, -1)],
            )

    def test_rejects_event_after_chute_end(self, make_event):
        with pytest.raises(
                ValueError,
                match="Chute events must be within the chute's length",
        ):
            Chute(
                from_dist=100,
                length=200,
                events=[make_event(1, 201)],
            )

    def test_accepts_events_at_chute_boundaries(self, make_event):
        chute = Chute(
            from_dist=100,
            length=200,
            events=[
                make_event(1, 0),
                make_event(2, 200),
            ],
        )

        assert len(chute.events) == 2

    def test_sorts_events_by_trigger_at_then_id(self, make_event):
        chute = Chute(
            from_dist=100,
            length=200,
            events=[
                make_event(3, 100),
                make_event(2, 50),
                make_event(1, 100),
            ],
        )

        assert event_data(chute.events) == [
            (2, 50),
            (1, 100),
            (3, 100),
        ]

    def test_chute_is_frozen(self):
        chute = Chute(
            from_dist=100,
            length=200,
            events=[],
        )

        with pytest.raises(AttributeError):
            chute.length = 300


# ------------------------------------------------------------------
# Chute event merging
# ------------------------------------------------------------------


class TestMergeChuteEvents:

    def test_merges_linear_chute_events(
            self,
            linear_layout,
            make_event,
    ):
        chute = Chute(
            from_dist=300,
            length=200,
            events=[
                make_event(10, 50),
                make_event(11, 100),
            ],
        )

        events = linear_layout.events_until(600, chute)

        assert (10, 250) in event_data(events)
        assert (11, 200) in event_data(events)

    def test_merges_loop_chute_events(
            self,
            loop_layout,
            make_event,
    ):
        chute = Chute(
            from_dist=300,
            length=200,
            events=[
                make_event(10, 50),
                make_event(11, 100),
            ],
        )

        events = loop_layout.events_until(1500, chute)

        assert (10, 150) in event_data(events)
        assert (11, 100) in event_data(events)

    def test_does_not_merge_events_at_or_after_total_distance(
            self,
            linear_layout,
            make_event,
    ):
        chute = Chute(
            from_dist=300,
            length=300,
            events=[
                make_event(10, 300),
                make_event(11, 200),
            ],
        )

        events = linear_layout.events_until(600, chute)

        assert all(event.id != 10 for event in events)
        assert (11, 100) in event_data(events)

    def test_stops_merging_at_first_event_beyond_distance(
            self,
            linear_layout,
            make_event,
    ):
        chute = Chute(
            from_dist=300,
            length=200,
            events=[
                make_event(10, 50),
                make_event(11, 150),
                make_event(12, 200),
            ],
        )

        events = linear_layout.events_until(400, chute)

        assert (10, 50) in event_data(events)
        assert (11, -50) not in event_data(events)
        assert (12, -100) not in event_data(events)

    def test_loop_chute_events_account_for_completed_laps(
            self,
            loop_layout,
            make_event,
    ):
        chute = Chute(
            from_dist=300,
            length=200,
            events=[
                make_event(10, 50),
            ],
        )

        events = loop_layout.events_until(2500, chute)

        assert (10, 150) in event_data(events)

    def test_merged_events_are_sorted(
            self,
            linear_layout,
            make_event,
    ):
        chute = Chute(
            from_dist=300,
            length=200,
            events=[
                make_event(10, 50),
                make_event(11, 100),
            ],
        )

        events = linear_layout.events_until(600, chute)

        assert event_data(events) == sorted(
            event_data(events),
            key=lambda item: (item[1], item[0]),
        )

    def test_does_not_mutate_original_chute_events(
            self,
            linear_layout,
            make_event,
    ):
        chute = Chute(
            from_dist=300,
            length=200,
            events=[
                make_event(10, 100),
                make_event(11, 50),
            ],
        )

        original = event_data(chute.events)

        linear_layout.events_until(600, chute)

        assert event_data(chute.events) == original


# ------------------------------------------------------------------
# events_until integration
# ------------------------------------------------------------------


class TestEventsUntil:

    def test_without_chute_uses_track_events(self, linear_layout):
        events = linear_layout.events_until(600)

        assert event_data(events) == [
            (3, 100),
            (2, 400),
            (1, 600),
        ]

    def test_with_chute_merges_track_and_chute_events(
            self,
            linear_layout,
            make_event,
    ):
        chute = Chute(
            from_dist=300,
            length=200,
            events=[
                make_event(10, 50),
            ],
        )

        events = linear_layout.events_until(600, chute)

        assert (1, 600) in event_data(events)
        assert (2, 400) in event_data(events)
        assert (10, 250) in event_data(events)

    def test_returns_sorted_events_with_chute(self, loop_layout, make_event):
        chute = Chute(
            from_dist=300,
            length=200,
            events=[
                make_event(10, 50),
            ],
        )

        events = loop_layout.events_until(1500, chute)

        assert event_data(events) == sorted(
            event_data(events),
            key=lambda item: (item[1], item[0]),
        )
