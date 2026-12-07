from math import pi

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


def main() -> None:
    polar = PolarPoint(5.0, pi / 3.0)
    cartesian_2d = CartesianPoint2D.from_polar(polar)
    restored_polar = PolarPoint.from_cartesian(cartesian_2d)

    spherical = SphericalPoint(8.0, pi / 4.0, pi / 3.0)
    cartesian_3d = CartesianPoint3D.from_spherical(spherical)
    restored_spherical = SphericalPoint.from_cartesian(cartesian_3d)

    second_polar = PolarPoint(4.0, pi)
    second_cartesian_2d = CartesianPoint2D.from_polar(second_polar)

    second_spherical = SphericalPoint(8.0, 3.0 * pi / 4.0, pi / 2.0)
    second_cartesian_3d = CartesianPoint3D.from_spherical(second_spherical)

    print("Лабораторно-практичне заняття №1")
    print("Програмні моделі систем координат\n")
    print("Перевірка перетворень:")
    print(f"  PolarPoint              = {polar}")
    print(f"  -> CartesianPoint2D     = {cartesian_2d}")
    print(f"  -> PolarPoint           = {restored_polar}")
    print(f"  Похибка радіуса         = {abs(polar.radius - restored_polar.radius):.3e}")
    print(f"  Похибка кута            = {abs(polar.angle - restored_polar.angle):.3e}\n")
    print(f"  SphericalPoint          = {spherical}")
    print(f"  -> CartesianPoint3D     = {cartesian_3d}")
    print(f"  -> SphericalPoint       = {restored_spherical}")
    print(f"  Похибка радіуса         = {abs(spherical.radius - restored_spherical.radius):.3e}")
    print(f"  Похибка азимута         = {abs(spherical.azimuth - restored_spherical.azimuth):.3e}")
    print(f"  Похибка полярного кута  = {abs(spherical.polar_angle - restored_spherical.polar_angle):.3e}\n")
    print("Перевірка відстаней:")
    print(f"  2D, полярна формула     = {polar_distance(polar, second_polar):.10f}")
    print(
        "  2D, декартова формула  = "
        f"{cartesian_distance_2d(cartesian_2d, second_cartesian_2d):.10f}"
    )
    print(f"  3D, сферична хорда      = {spherical_chord_distance(spherical, second_spherical):.10f}")
    print(
        "  3D, декартова формула  = "
        f"{cartesian_distance_3d(cartesian_3d, second_cartesian_3d):.10f}"
    )
    print(f"  3D, дугова відстань     = {spherical_arc_distance(spherical, second_spherical):.10f}")


if __name__ == "__main__":
    main()
