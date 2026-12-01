from .event_builder import EventBuilder
from .events import Straight, Slope, Corner, SurfaceChange
from .racetrack import Racetrack
from .track_layout import TrackLayout, Chute


class Tokyo(Racetrack):
    NAME = "Tokyo"
    turf_main = TrackLayout(
        type="loop",
        length=2083,
        width=30,
        events=[
            Straight(trigger_at=0, type=1, straight_id=1, is_start=False),
            Slope(trigger_at=471, gradient=1.19, length=176),
            Straight(trigger_at=525, type=1, straight_id=1, is_start=True),
            Corner(trigger_at=770, number=4, length=245, direction=-1),
            Slope(trigger_at=882, gradient=0.1, length=411),
            Corner(trigger_at=1035, number=3, length=265, direction=-1),
            Straight(trigger_at=1035, type=2, straight_id=2, is_start=False),
            Slope(trigger_at=1145, gradient=-0.84, length=263),
            Slope(trigger_at=1281, gradient=1.75, length=80),
            Straight(trigger_at=1479, type=2, straight_id=2, is_start=True),
            Corner(trigger_at=1737, number=2, length=258, direction=-1),
            Slope(trigger_at=1898, gradient=-0.28, length=617),
            Corner(trigger_at=2000, number=1, length=263, direction=-1),
            Straight(trigger_at=2000, type=1, straight_id=1, is_start=False),
            Straight(trigger_at=2083, type=1, straight_id=1, is_start=True)
        ]
    )

    dirt_main = TrackLayout(
        type="loop",
        length=1899,
        width=25,
        events=[
            Straight(trigger_at=0, type=1, straight_id=1, is_start=False),
            Slope(trigger_at=501, gradient=0.83, length=302),
            Straight(trigger_at=501, type=1, straight_id=1, is_start=True),
            Corner(trigger_at=723, number=4, length=222, direction=-1),
            Corner(trigger_at=946, number=3, length=223, direction=-1),
            Straight(trigger_at=946, type=2, straight_id=2, is_start=False),
            Slope(trigger_at=1015, gradient=-0.76, length=195),
            Slope(trigger_at=1208, gradient=0.66, length=118),
            Straight(trigger_at=1386, type=2, straight_id=2, is_start=True),
            Corner(trigger_at=1616, number=2, length=230, direction=-1),
            Corner(trigger_at=1840, number=1, length=224, direction=-1),
            Straight(trigger_at=1840, type=1, straight_id=1, is_start=False),
            Slope(trigger_at=1898, gradient=-0.26, length=690),
            Straight(trigger_at=1899, type=1, straight_id=1, is_start=True)
        ]
    )

    niigata_straight = TrackLayout(
        type="linear",
        length=1000,
        width=25,
        events=[
            Straight(trigger_at=0, type=1, straight_id=1, is_start=False),
            Slope(trigger_at=460, gradient=-0.71, length=134),
            Slope(trigger_at=561, gradient=0.6, length=101),
            Slope(trigger_at=760, gradient=-1.0, length=199),
            Slope(trigger_at=1000, gradient=0.8, length=240),
            Straight(trigger_at=1000, type=1, straight_id=1, is_start=True)
        ]
    )

    t2000_chute = Chute(
        from_dist=1479,
        length=521,
        events=[
            Straight(trigger_at=91, type=2, straight_id=2, is_start=True),
            Slope(trigger_at=134, gradient=-0.28, length=332),
            Corner(trigger_at=366, number=2, direction=-1, length=275),
        ]
    )

    DIST_CONFIGS = {
        "turf": Racetrack.make_track_config(
            turf_main,
            "main",
            {1400, 1600, 1800, 2300, 2400, 2500, 2600, 3400}
        )
            | Racetrack.make_track_config(
            turf_main,
            "main",
            {2000},
            chute=t2000_chute
        )
            | Racetrack.make_track_config(
            niigata_straight,
            "straight",
            {1000}
        ),
        "dirt": Racetrack.make_track_config(
            dirt_main,
            "main",
            {1200, 1300, 1400, 1600, 2100, 2400}
        )
    }

    METADATA = {
        "id": "track_10006",
        "name": "Tokyo",
        "abbr": "TKY",
        "desc": "Japan's premier racecourse. Home to prestigious events like "
                "the Japanese Derby and Japan Cup.",

        "country": "Japan",
        "jurisdiction": "JRA",

        "surfaces": ["turf", "dirt"],
        "track_types": ["flat", "jump"],

        "courses": {
            "turf": [
                {
                    "id": "turf_main",
                    "name": "Main",
                    "type": "flat",
                    "homestraight_length": 525,
                    "total_length": 2083,
                    "direction": "left",
                },
                {
                    "id": "turf_jump",
                    "name": "Jump",
                    "type": "jump",
                    "obstacles": 9,
                    "total_length": 1675,
                    "direction": "left",
                },
            ],
            "dirt": [
                {
                    "id": "dirt_main",
                    "name": "Main",
                    "type": "flat",
                    "homestraight_length": 501,
                    "total_length": 1899,
                    "direction": "left",
                },
            ]
        },
    }

    @staticmethod
    def build_turf_1400_main(events: EventBuilder):
        events.insert(
            0,
            Slope(trigger_at=0, gradient=-0.28, length=119)
        )
        events.insert(
            0,
            Straight(trigger_at=0, type=2, straight_id=2, is_start=True)
        )

    @staticmethod
    def build_turf_1600_main(events: EventBuilder):
        events.modify(
            0,
            trigger_at=0
        )

    @staticmethod
    def build_turf_1800_main(events: EventBuilder):
        events.modify(
            0,
            trigger_at=160, length=171
        )

    # This method is functionally the same as defining the t2000_chute.
    # It's left here as an example to show two ways of approaching similar
    # physical geometry.
    # For small chutes (e.g. Tokyo Dirt 1600m) it is preferable
    # to use EventBuilder.
    # For larger chutes with more advanced geometry/chutes containing
    # multiple starting positions (e.g. Santa Anita Park's hillside turf
    # chute), use Chute instead.

    # @staticmethod
    # def build_turf_2000_main(events: EventBuilder):
    #     events.remove(0, 1)
    #     events.modify(
    #         0,
    #         trigger_at=387, length=332
    #     )
    #     events.modify(
    #         1,
    #         trigger_at=155, length=275
    #     )
    #     events.modify(
    #         2,
    #         trigger_at=430
    #     )

    @staticmethod
    def build_turf_2300_main(events: EventBuilder):
        events.insert(
            0,
            Straight(trigger_at=0, type=1, straight_id=1, is_start=True)
        )

    @staticmethod
    def build_turf_2400_main(events: EventBuilder):
        events.insert(
            0,
            Slope(trigger_at=0, gradient=1.19, length=22)
        )
        events.insert(
            0,
            Straight(trigger_at=0, type=1, straight_id=1, is_start=True)
        )

    @staticmethod
    def build_turf_2500_main(events: EventBuilder):
        events.insert(
            0,
            Straight(trigger_at=0, type=1, straight_id=1, is_start=True)
        )
        events.insert(
            0,
            Slope(trigger_at=0, gradient=1.19, length=122)
        )

    @staticmethod
    def build_turf_3400_main(events: EventBuilder):
        events.insert(
            0,
            Straight(trigger_at=0, type=2, straight_id=2, is_start=True)
        )
        events.insert(
            0,
            Slope(trigger_at=0, gradient=-0.28, length=36)
        )

    @staticmethod
    def build_dirt_1200_main(events: EventBuilder):
        events.insert(
            0,
            Straight(trigger_at=0, type=2, straight_id=2, is_start=True)
        )

    @staticmethod
    def build_dirt_1300_main(events: EventBuilder):
        events.insert(
            0,
            Straight(trigger_at=0, type=2, straight_id=2, is_start=True)
        )

    @staticmethod
    def build_dirt_1400_main(events: EventBuilder):
        events.modify(
            0,
            trigger_at=0
        )

    @staticmethod
    def build_dirt_1600_main(events: EventBuilder):
        events.modify(
            0,
            trigger_at=0
        )
        events.insert(
            1,
            SurfaceChange(
                trigger_at=0,
                change_to="turf",
                length=100
            )
        )

    @staticmethod
    def build_dirt_2100_main(events: EventBuilder):
        events.insert(
            0,
            Straight(trigger_at=0, type=1, straight_id=1, is_start=True)
        )

    @staticmethod
    def build_dirt_2400_main(events: EventBuilder):
        events.insert(
            0,
            Straight(trigger_at=0, type=1, straight_id=1, is_start=True)
        )
