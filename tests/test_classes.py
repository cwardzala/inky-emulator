import pytest

from inky_emulator import InkyImpression, InkyPHAT, InkyWHAT


class TestInkyPHAT:
    def test_dimensions(self) -> None:
        inky = InkyPHAT("black")
        assert inky.width == 212
        assert inky.height == 104
        assert inky.resolution == (212, 104)

    def test_colour_stored(self) -> None:
        assert InkyPHAT("red").colour == "red"
        assert InkyPHAT("yellow").colour == "yellow"
        assert InkyPHAT("black").colour == "black"

    def test_constants(self) -> None:
        inky = InkyPHAT("red")
        assert inky.WHITE == 0
        assert inky.BLACK == 1
        assert inky.RED == 2
        assert inky.YELLOW == 2

    def test_invalid_colour(self) -> None:
        with pytest.raises(ValueError):
            InkyPHAT("purple")

    def test_setup_is_noop(self) -> None:
        InkyPHAT("black").setup()

    def test_set_border_and_pixel(self) -> None:
        inky = InkyPHAT("black")
        inky.set_border(inky.BLACK)
        inky.set_pixel(0, 0, inky.WHITE)


class TestInkyWHAT:
    def test_dimensions(self) -> None:
        inky = InkyWHAT("black")
        assert inky.width == 400
        assert inky.height == 300
        assert inky.resolution == (400, 300)

    def test_colour_stored(self) -> None:
        assert InkyWHAT("yellow").colour == "yellow"

    def test_constants(self) -> None:
        inky = InkyWHAT("yellow")
        assert inky.WHITE == 0
        assert inky.BLACK == 1
        assert inky.YELLOW == 2

    def test_invalid_colour(self) -> None:
        with pytest.raises(ValueError):
            InkyWHAT("blue")


class TestInkyImpression:
    @pytest.mark.parametrize(
        "size,w,h",
        [
            (4.0, 640, 400),
            (5.7, 600, 448),
            (7.3, 800, 480),
        ],
    )
    def test_dimensions(self, size: float, w: int, h: int) -> None:
        inky = InkyImpression(size)
        assert inky.width == w
        assert inky.height == h
        assert inky.resolution == (w, h)

    def test_default_size(self) -> None:
        inky = InkyImpression()
        assert inky.width == 800

    def test_colour_is_multi(self) -> None:
        assert InkyImpression().colour == "multi"

    def test_constants(self) -> None:
        inky = InkyImpression()
        assert inky.BLACK == 0
        assert inky.WHITE == 1
        assert inky.GREEN == 2
        assert inky.BLUE == 3
        assert inky.RED == 4
        assert inky.YELLOW == 5
        assert inky.ORANGE == 6
        assert inky.CLEAN == 7

    def test_invalid_size(self) -> None:
        with pytest.raises(ValueError):
            InkyImpression(6.0)
