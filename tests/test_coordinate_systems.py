import math
import unittest
from dataclasses import FrozenInstanceError

from coordinate_systems import (
    CartesianPoint2D,
    CartesianPoint3D,
    PolarPoint,
    SphericalPoint,
    cartesian_distance_2d,
    cartesian_distance_3d,
    polar_distance,
    spherical_arc_distance,
    spherical_chord_distance,
)


class ConversionTests(unittest.TestCase):
    def test_polar_round_trip_in_all_quadrants(self) -> None:
        for point in (
            CartesianPoint2D(3.0, 4.0),
            CartesianPoint2D(-3.0, 4.0),
            CartesianPoint2D(-3.0, -4.0),
            CartesianPoint2D(3.0, -4.0),
        ):
            restored = CartesianPoint2D.from_polar(PolarPoint.from_cartesian(point))
            self.assertAlmostEqual(point.x, restored.x)
            self.assertAlmostEqual(point.y, restored.y)

    def test_spherical_round_trip(self) -> None:
        for point in (
            CartesianPoint3D(1.0, 2.0, 3.0),
            CartesianPoint3D(-4.0, 5.0, -6.0),
            CartesianPoint3D(0.0, 0.0, 0.0),
        ):
            restored = CartesianPoint3D.from_spherical(SphericalPoint.from_cartesian(point))
            self.assertAlmostEqual(point.x, restored.x)
            self.assertAlmostEqual(point.y, restored.y)
            self.assertAlmostEqual(point.z, restored.z)

    def test_models_are_immutable(self) -> None:
        point = CartesianPoint2D(1.0, 2.0)
        with self.assertRaises(FrozenInstanceError):
            point.x = 3.0

    def test_invalid_values_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            PolarPoint(-1.0, 0.0)
        with self.assertRaises(ValueError):
            CartesianPoint2D(math.inf, 0.0)


class DistanceTests(unittest.TestCase):
    def test_polar_and_cartesian_2d_distances_match(self) -> None:
        first = PolarPoint(5.0, math.pi / 6.0)
        second = PolarPoint(7.0, 5.0 * math.pi / 4.0)
        cartesian_first = CartesianPoint2D.from_polar(first)
        cartesian_second = CartesianPoint2D.from_polar(second)
        self.assertAlmostEqual(
            polar_distance(first, second),
            cartesian_distance_2d(cartesian_first, cartesian_second),
        )

    def test_spherical_chord_and_cartesian_3d_distances_match(self) -> None:
        first = SphericalPoint(5.0, math.pi / 6.0, math.pi / 3.0)
        second = SphericalPoint(8.0, -math.pi / 4.0, 2.0 * math.pi / 3.0)
        cartesian_first = CartesianPoint3D.from_spherical(first)
        cartesian_second = CartesianPoint3D.from_spherical(second)
        self.assertAlmostEqual(
            spherical_chord_distance(first, second),
            cartesian_distance_3d(cartesian_first, cartesian_second),
        )

    def test_arc_distance_for_quarter_circle(self) -> None:
        first = SphericalPoint(10.0, 0.0, math.pi / 2.0)
        second = SphericalPoint(10.0, math.pi / 2.0, math.pi / 2.0)
        self.assertAlmostEqual(spherical_arc_distance(first, second), 5.0 * math.pi)

    def test_arc_distance_rejects_different_radii(self) -> None:
        first = SphericalPoint(10.0, 0.0, math.pi / 2.0)
        second = SphericalPoint(11.0, math.pi / 2.0, math.pi / 2.0)
        with self.assertRaises(ValueError):
            spherical_arc_distance(first, second)

    def test_identical_points_have_zero_distance(self) -> None:
        polar = PolarPoint(5.0, 0.7)
        spherical = SphericalPoint(5.0, 0.7, 1.2)
        self.assertEqual(polar_distance(polar, polar), 0.0)
        self.assertEqual(spherical_chord_distance(spherical, spherical), 0.0)
        self.assertEqual(spherical_arc_distance(spherical, spherical), 0.0)


if __name__ == "__main__":
    unittest.main()
