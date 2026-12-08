import pytest

from horseracing_sim.constants import Surface
from horseracing_sim.models.track_layout import TrackLayout, Chute
from horseracing_sim.models.racetrack import (
    Racetrack,
    TrackConfig,
    _normalise_dist_configs,
    _validate_dist_configs,
    _parse_surface,
)


@pytest.fixture
def surface():
    return next(iter(Surface))


@pytest.fixture
def track():
    return TrackLayout(
        type="loop",
        width=20.0,
        length=2000,
        events=[],
    )


@pytest.fixture
def chute():
    return Chute(
        from_dist=500,
        length=200,
        events=[],
    )


@pytest.fixture
def track_config(track):
    return TrackConfig(track=track)


@pytest.fixture
def racetrack_class(surface, track_config):
    return type(
        "TestRacetrack",
        (Racetrack,),
        {
            "NAME": "Test Track",
            "DIST_CONFIGS": {
                surface: {
                    (1000, "loop"): track_config,
                    (2000, "loop"): track_config,
                    (2000, "linear"): track_config,
                }
            },
        },
    )


# ------------------------------------------------------------------
# TrackConfig
# ------------------------------------------------------------------


class TestTrackConfig:

    def test_creates_track_config(self, track):
        config = TrackConfig(track=track)

        assert config.track is track
        assert config.chute is None

    def test_creates_track_config_with_chute(self, track, chute):
        config = TrackConfig(
            track=track,
            chute=chute,
        )

        assert config.track is track
        assert config.chute is chute

    def test_track_config_is_frozen(self, track):
        config = TrackConfig(track=track)

        with pytest.raises(AttributeError):
            config.track = None

    def test_track_config_is_slotted(self, track):
        config = TrackConfig(track=track)

        with pytest.raises(AttributeError):
            config.extra = "value"


# ------------------------------------------------------------------
# Racetrack subclass initialization
# ------------------------------------------------------------------


class TestRacetrackInitialization:

    def test_requires_name(self):
        with pytest.raises(
                AttributeError,
                match="MissingName has no NAME attribute",
        ):
            type(
                "MissingName",
                (Racetrack,),
                {
                    "DIST_CONFIGS": {},
                },
            )

    def test_requires_dist_configs(self):
        with pytest.raises(
                AttributeError,
                match="MissingConfigs has no DIST_CONFIGS attribute",
        ):
            type(
                "MissingConfigs",
                (Racetrack,),
                {
                    "NAME": "Test Track",
                },
            )

    def test_name_must_be_string(self):
        with pytest.raises(
                TypeError,
                match="NAME must be a string",
        ):
            type(
                "InvalidName",
                (Racetrack,),
                {
                    "NAME": 123,
                    "DIST_CONFIGS": {},
                },
            )

    def test_normalizes_dist_configs(self, racetrack_class, surface):
        assert isinstance(racetrack_class.DIST_CONFIGS, dict)
        assert surface in racetrack_class.DIST_CONFIGS

    def test_sets_metadata_version(self, racetrack_class):
        assert racetrack_class.METADATA["version"] == "trackmeta-0.1.0"

    def test_metadata_is_class_level(self, racetrack_class):
        assert isinstance(racetrack_class.METADATA, dict)

    def test_valid_subclass_can_be_created(self, surface, track_config):
        cls = type(
            "ValidTrack",
            (Racetrack,),
            {
                "NAME": "Valid Track",
                "DIST_CONFIGS": {
                    surface: {
                        (1000, "loop"): track_config,
                    }
                },
            },
        )

        assert cls.NAME == "Valid Track"


# ------------------------------------------------------------------
# get_layout
# ------------------------------------------------------------------


class TestGetTrack:

    def test_returns_matching_track_config(
            self,
            racetrack_class,
            surface,
            track_config,
    ):
        result = racetrack_class.get_layout(
            surface,
            1000,
            "loop",
        )

        assert result is track_config

    def test_returns_correct_config_for_distance_and_layout(
            self,
            racetrack_class,
            surface,
            track_config,
    ):
        result = racetrack_class.get_layout(
            surface,
            2000,
            "linear",
        )

        assert result is track_config

    def test_raises_for_unconfigured_surface(self, surface):
        cls = type(
            "EmptyTrack",
            (Racetrack,),
            {
                "NAME": "Empty Track",
                "DIST_CONFIGS": {},
            },
        )

        with pytest.raises(
                KeyError,
                match="No tracks configured",
        ):
            cls.get_layout(surface, 1000, "loop")

    def test_error_lists_available_surfaces(self, surface):
        cls = type(
            "SurfaceTrack",
            (Racetrack,),
            {
                "NAME": "Surface Track",
                "DIST_CONFIGS": {
                    surface: {},
                },
            },
        )

        available_surface = next(iter(Surface))

        with pytest.raises(KeyError) as exc_info:
            cls.get_layout(
                type("MissingSurface", (), {"name": "MISSING"})(),
                1000,
                "loop",
            )

        assert "Available surfaces" in str(exc_info.value)
        assert available_surface.name.lower() in str(exc_info.value)

    def test_raises_when_layout_is_not_configured(
            self,
            racetrack_class,
            surface,
    ):
        with pytest.raises(KeyError) as exc_info:
            racetrack_class.get_layout(
                surface,
                1000,
                "linear",
            )

        assert "Available layouts for this distance" in str(exc_info.value)
        assert "loop" in str(exc_info.value)

    def test_raises_when_distance_is_not_configured(
            self,
            racetrack_class,
            surface,
    ):
        with pytest.raises(KeyError) as exc_info:
            racetrack_class.get_layout(
                surface,
                3000,
                "loop",
            )

        assert "Available distances" in str(exc_info.value)
        assert "1000" in str(exc_info.value)
        assert "2000" in str(exc_info.value)


# ------------------------------------------------------------------
# _get_builder
# ------------------------------------------------------------------


class TestGetBuilder:

    def test_returns_none_when_builder_does_not_exist(
            self,
            racetrack_class,
            surface,
    ):
        result = racetrack_class._get_builder(
            surface,
            1000,
            "loop",
        )

        assert result is None

    def test_returns_matching_builder(self, surface):
        def builder(event_builder):
            return None

        cls = type(
            "BuilderTrack",
            (Racetrack,),
            {
                "NAME": "Builder Track",
                "DIST_CONFIGS": {},
                f"build_{surface.name.lower()}_1000_loop": staticmethod(
                    builder
                ),
            },
        )

        result = cls._get_builder(
            surface,
            1000,
            "loop",
        )

        assert result is builder

    def test_returns_bound_classmethod_builder(self, surface):
        calls = []

        def builder(cls, event_builder):
            calls.append(cls)

        cls = type(
            "ClassMethodTrack",
            (Racetrack,),
            {
                "NAME": "Class Method Track",
                "DIST_CONFIGS": {},
                f"build_{surface.name.lower()}_1000_loop": classmethod(
                    builder
                ),
            },
        )

        result = cls._get_builder(surface, 1000, "loop")

        assert result is not None

        result(None)

        assert calls == [cls]

    def test_raises_when_builder_is_not_callable(self, surface):
        cls = type(
            "InvalidBuilderTrack",
            (Racetrack,),
            {
                "NAME": "Invalid Builder Track",
                "DIST_CONFIGS": {},
                f"build_{surface.name.lower()}_1000_loop": 123,
            },
        )

        with pytest.raises(
                TypeError,
                match="must be callable",
        ):
            cls._get_builder(surface, 1000, "loop")


# ------------------------------------------------------------------
# get_course
# ------------------------------------------------------------------


class TestGetCourse:

    def test_parses_surface_string(
            self,
            racetrack_class,
            surface,
            monkeypatch,
    ):
        calls = {}

        class MockEventBuilder:
            def __init__(self, events):
                calls["events"] = events

            def build(self):
                return []

        class MockCourse:
            def __init__(self, **kwargs):
                calls["course"] = kwargs

        monkeypatch.setattr(
            "horseracing_sim.models.racetrack.EventBuilder",
            MockEventBuilder,
        )
        monkeypatch.setattr(
            "horseracing_sim.models.racetrack.Course",
            MockCourse,
        )

        result = racetrack_class.get_course(
            surface.name.lower(),
            "loop",
            1000,
        )

        assert isinstance(result, MockCourse)
        assert calls["course"]["surface"] == surface

    def test_accepts_surface_enum(
            self,
            racetrack_class,
            surface,
            monkeypatch,
    ):
        class MockEventBuilder:
            def __init__(self, events):
                pass

            def build(self):
                return []

        class MockCourse:
            def __init__(self, **kwargs):
                self.kwargs = kwargs

        monkeypatch.setattr(
            "horseracing_sim.models.racetrack.EventBuilder",
            MockEventBuilder,
        )
        monkeypatch.setattr(
            "horseracing_sim.models.racetrack.Course",
            MockCourse,
        )

        course = racetrack_class.get_course(
            surface,
            "loop",
            1000,
        )

        assert course.kwargs["surface"] == surface

    def test_passes_track_events_to_event_builder(
            self,
            racetrack_class,
            track,
            surface,
            monkeypatch,
    ):
        calls = {}

        expected_events = ["event-1", "event-2"]

        def events_until(self, distance, chute):
            calls["events_until"] = (distance, chute)
            return expected_events

        monkeypatch.setattr(
            TrackLayout,
            "events_until",
            events_until,
        )

        class MockEventBuilder:
            def __init__(self, events):
                calls["events"] = events

            def build(self):
                return []

        class MockCourse:
            def __init__(self, **kwargs):
                pass

        monkeypatch.setattr(
            "horseracing_sim.models.racetrack.EventBuilder",
            MockEventBuilder,
        )
        monkeypatch.setattr(
            "horseracing_sim.models.racetrack.Course",
            MockCourse,
        )

        racetrack_class.get_course(
            surface,
            "loop",
            1000,
        )

        assert calls["events"] == expected_events
        assert calls["events_until"] == (1000, None)

    def test_passes_chute_to_events_until(
            self,
            surface,
            track,
            chute,
            monkeypatch,
    ):
        calls = {}

        def events_until(self, distance, actual_chute):
            calls["args"] = (distance, actual_chute)
            return []

        monkeypatch.setattr(
            TrackLayout,
            "events_until",
            events_until,
        )

        cls = type(
            "ChuteTrack",
            (Racetrack,),
            {
                "NAME": "Chute Track",
                "DIST_CONFIGS": {
                    surface: {
                        (1000, "loop"): TrackConfig(
                            track=track,
                            chute=chute,
                        ),
                    },
                },
            },
        )

        class MockEventBuilder:
            def __init__(self, events):
                pass

            def build(self):
                return []

        class MockCourse:
            def __init__(self, **kwargs):
                pass

        monkeypatch.setattr(
            "horseracing_sim.models.racetrack.EventBuilder",
            MockEventBuilder,
        )
        monkeypatch.setattr(
            "horseracing_sim.models.racetrack.Course",
            MockCourse,
        )

        cls.get_course(surface, "loop", 1000)

        assert calls["args"] == (1000, chute)

    def test_calls_custom_event_builder(
            self,
            surface,
            track,
            monkeypatch,
    ):
        calls = []

        def custom_builder(event_builder):
            calls.append(event_builder)

        cls = type(
            "CustomBuilderTrack",
            (Racetrack,),
            {
                "NAME": "Custom Builder Track",
                "DIST_CONFIGS": {
                    surface: {
                        (1000, "loop"): TrackConfig(track),
                    },
                },
                f"build_{surface.name.lower()}_1000_loop": staticmethod(
                    custom_builder
                ),
            },
        )

        class MockEventBuilder:
            def __init__(self, events):
                pass

            def build(self):
                return []

        class MockCourse:
            def __init__(self, **kwargs):
                pass

        monkeypatch.setattr(
            "horseracing_sim.models.racetrack.EventBuilder",
            MockEventBuilder,
        )
        monkeypatch.setattr(
            "horseracing_sim.models.racetrack.Course",
            MockCourse,
        )

        cls.get_course(surface, "loop", 1000)

        assert len(calls) == 1
        assert isinstance(calls[0], MockEventBuilder)

    def test_does_not_require_custom_event_builder(
            self,
            racetrack_class,
            surface,
            monkeypatch,
    ):
        class MockEventBuilder:
            def __init__(self, events):
                pass

            def build(self):
                return []

        class MockCourse:
            def __init__(self, **kwargs):
                pass

        monkeypatch.setattr(
            "horseracing_sim.models.racetrack.EventBuilder",
            MockEventBuilder,
        )
        monkeypatch.setattr(
            "horseracing_sim.models.racetrack.Course",
            MockCourse,
        )

        course = racetrack_class.get_course(
            surface,
            "loop",
            1000,
        )

        assert isinstance(course, MockCourse)

    def test_passes_correct_course_attributes(
            self,
            racetrack_class,
            surface,
            monkeypatch,
    ):
        calls = {}

        class MockEventBuilder:
            def __init__(self, events):
                pass

            def build(self):
                return ["built-event"]

        class MockCourse:
            def __init__(self, **kwargs):
                calls.update(kwargs)

        monkeypatch.setattr(
            "horseracing_sim.models.racetrack.EventBuilder",
            MockEventBuilder,
        )
        monkeypatch.setattr(
            "horseracing_sim.models.racetrack.Course",
            MockCourse,
        )

        racetrack_class.get_course(
            surface,
            "loop",
            1000,
        )

        assert calls == {
            "name": "Test Track",
            "surface": surface,
            "distance": 1000,
            "layout": "loop",
            "width": 20.0,
            "events": ["built-event"],
        }

    @pytest.mark.parametrize(
        "invalid_surface",
        ["unknown", "grass", "invalid"],
    )
    def test_rejects_invalid_surface_string(
            self,
            racetrack_class,
            invalid_surface,
    ):
        with pytest.raises(
                ValueError,
                match="Invalid surface",
        ):
            racetrack_class.get_course(
                invalid_surface,
                "loop",
                1000,
            )


# ------------------------------------------------------------------
# make_track_config
# ------------------------------------------------------------------


class TestMakeTrackConfig:

    def test_creates_configuration_for_single_distance(self, track):
        result = Racetrack.make_track_config(
            track,
            "loop",
            [1000],
        )

        assert list(result) == [(1000, "loop")]
        assert result[(1000, "loop")].track is track
        assert result[(1000, "loop")].chute is None

    def test_creates_configuration_for_multiple_distances(self, track):
        result = Racetrack.make_track_config(
            track,
            "loop",
            [1000, 2000, 3000],
        )

        assert set(result) == {
            (1000, "loop"),
            (2000, "loop"),
            (3000, "loop"),
        }

    def test_supports_chute(self, track, chute):
        result = Racetrack.make_track_config(
            track,
            "linear",
            [1000, 2000],
            chute,
        )

        assert result[(1000, "linear")].chute is chute
        assert result[(2000, "linear")].chute is chute

    def test_supports_generator_distances(self, track):
        distances = (distance for distance in [1000, 2000])

        result = Racetrack.make_track_config(
            track,
            "loop",
            distances,
        )

        assert len(result) == 2

    def test_rejects_empty_distances(self, track):
        with pytest.raises(
                ValueError,
                match="At least one distance",
        ):
            Racetrack.make_track_config(
                track,
                "loop",
                [],
            )

    @pytest.mark.parametrize("distances", ["1000", b"1000"])
    def test_rejects_string_distances(self, track, distances):
        with pytest.raises(
                TypeError,
                match="iterable of integers",
        ):
            Racetrack.make_track_config(
                track,
                "loop",
                distances,
            )

    @pytest.mark.parametrize(
        "distance",
        [999, 5001, 0, -1000],
    )
    def test_rejects_distances_outside_range(self, track, distance):
        with pytest.raises(
                ValueError,
                match=r"range \[1000, 5000\]",
        ):
            Racetrack.make_track_config(
                track,
                "loop",
                [distance],
            )

    @pytest.mark.parametrize(
        "distance",
        [1000.0, 2000.5, "1000", None, True],
    )
    def test_rejects_non_integer_distances(self, track, distance):
        with pytest.raises(
                ValueError,
                match=r"range \[1000, 5000\]",
        ):
            Racetrack.make_track_config(
                track,
                "loop",
                [distance],
            )

    def test_rejects_duplicate_distances(self, track):
        with pytest.raises(
                ValueError,
                match="Duplicate distances",
        ):
            Racetrack.make_track_config(
                track,
                "loop",
                [1000, 2000, 1000],
            )

    def test_accepts_minimum_distance(self, track):
        result = Racetrack.make_track_config(
            track,
            "loop",
            [1000],
        )

        assert (1000, "loop") in result

    def test_accepts_maximum_distance(self, track):
        result = Racetrack.make_track_config(
            track,
            "loop",
            [5000],
        )

        assert (5000, "loop") in result


# ------------------------------------------------------------------
# _normalise_dist_configs
# ------------------------------------------------------------------


class TestNormaliseDistConfigs:

    def test_preserves_surface_enum_keys(self, surface, track_config):
        result = _normalise_dist_configs({
            surface: {
                (1000, "loop"): track_config,
            },
        })

        assert surface in result

    def test_converts_string_surface_keys(self, surface, track_config):
        result = _normalise_dist_configs({
            surface.name.lower(): {
                (1000, "loop"): track_config,
            },
        })

        assert surface in result
        assert (1000, "loop") in result[surface]

    def test_copies_inner_configuration(self, surface, track_config):
        original = {
            (1000, "loop"): track_config,
        }

        result = _normalise_dist_configs({
            surface: original,
        })

        assert result[surface] == original
        assert result[surface] is not original

    def test_rejects_duplicate_surface_representations(
            self,
            surface,
            track_config,
    ):
        with pytest.raises(
                ValueError,
                match="Duplicate configuration",
        ):
            _normalise_dist_configs({
                surface: {},
                surface.name.lower(): {
                    (1000, "loop"): track_config,
                },
            })

    def test_rejects_invalid_surface_string(self):
        with pytest.raises(
                ValueError,
                match="Invalid surface",
        ):
            _normalise_dist_configs({
                "invalid_surface": {},
            })


# ------------------------------------------------------------------
# _validate_dist_configs
# ------------------------------------------------------------------


class TestValidateDistConfigs:

    def test_accepts_valid_configuration(self, surface, track_config):
        config = {
            surface: {
                (1000, "loop"): track_config,
                (2000, "linear"): track_config,
            },
        }

        _validate_dist_configs(config)

    def test_rejects_non_dictionary_configuration(self):
        with pytest.raises(
                TypeError,
                match="DIST_CONFIGS must be a dictionary",
        ):
            _validate_dist_configs([])

    def test_rejects_invalid_surface_key(self, track_config):
        with pytest.raises(
                TypeError,
                match="Invalid surface key",
        ):
            _validate_dist_configs({
                "turf": {
                    (1000, "loop"): track_config,
                },
            })

    def test_rejects_non_dictionary_surface_config(self, surface):
        with pytest.raises(
                TypeError,
                match="must be a dictionary",
        ):
            _validate_dist_configs({
                surface: [],
            })

    @pytest.mark.parametrize(
        "invalid_key",
        [
            1000,
            "1000_loop",
            (1000,),
            (1000, "loop", "extra"),
        ],
    )
    def test_rejects_invalid_configuration_key(
            self,
            surface,
            invalid_key,
            track_config,
    ):
        with pytest.raises(
                TypeError,
                match="Invalid track configuration key",
        ):
            _validate_dist_configs({
                surface: {
                    invalid_key: track_config,
                },
            })

    def test_rejects_unhashable_configuration_key(self, surface):
        with pytest.raises(TypeError):
            _validate_dist_configs({
                surface: {
                    []: None,
                },
            })

    @pytest.mark.parametrize(
        "distance",
        [999, 5001, 0, -1],
    )
    def test_rejects_out_of_range_distance(
            self,
            surface,
            distance,
            track_config,
    ):
        with pytest.raises(
                ValueError,
                match="Invalid distance",
        ):
            _validate_dist_configs({
                surface: {
                    (distance, "loop"): track_config,
                },
            })

    @pytest.mark.parametrize(
        "distance",
        [1000.0, "1000", None, True],
    )
    def test_rejects_non_integer_distance(
            self,
            surface,
            distance,
            track_config,
    ):
        with pytest.raises(
                ValueError,
                match="Invalid distance",
        ):
            _validate_dist_configs({
                surface: {
                    (distance, "loop"): track_config,
                },
            })

    def test_rejects_non_string_layout(
            self,
            surface,
            track_config,
    ):
        with pytest.raises(
                TypeError,
                match="Expected a string",
        ):
            _validate_dist_configs({
                surface: {
                    (1000, 123): track_config,
                },
            })

    @pytest.mark.parametrize(
        "invalid_config",
        [
            None,
            {},
            "track",
            TrackLayout(
                type="loop",
                width=10.0,
                length=1000,
                events=[],
            ),
        ],
    )
    def test_rejects_invalid_track_config(
            self,
            surface,
            invalid_config,
    ):
        with pytest.raises(
                TypeError,
                match="Expected TrackConfig",
        ):
            _validate_dist_configs({
                surface: {
                    (1000, "loop"): invalid_config,
                },
            })


# ------------------------------------------------------------------
# _parse_surface
# ------------------------------------------------------------------


class TestParseSurface:

    def test_accepts_surface_enum(self, surface):
        assert _parse_surface(surface) is surface

    def test_accepts_lowercase_surface_name(self, surface):
        result = _parse_surface(surface.name.lower())

        assert result is surface

    def test_accepts_uppercase_surface_name(self, surface):
        result = _parse_surface(surface.name.upper())

        assert result is surface

    def test_accepts_mixed_case_surface_name(self, surface):
        result = _parse_surface(surface.name.capitalize())

        assert result is surface

    def test_rejects_unknown_surface_string(self):
        with pytest.raises(
                ValueError,
                match="Invalid surface",
        ):
            _parse_surface("unknown")

    @pytest.mark.parametrize(
        "invalid_value",
        [None, 123, 1.5, [], {}, True],
    )
    def test_rejects_non_string_non_enum_values(self, invalid_value):
        with pytest.raises(
                ValueError,
                match="Invalid surface",
        ):
            _parse_surface(invalid_value)
