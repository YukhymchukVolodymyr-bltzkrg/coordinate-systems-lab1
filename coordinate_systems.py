from dataclasses import dataclass
from math import acos, atan2, cos, hypot, isclose, isfinite, sin


def _require_finite(**coordinates: float) -> None:
    for name, value in coordinates.items():
        if not isfinite(value):
            raise ValueError(f"{name} must be finite")


def _require_radius(radius: float) -> None:
    _require_finite(radius=radius)
    if radius < 0.0:
        raise ValueError("radius must be non-negative")


def _clamp_unit(value: float) -> float:
    return max(-1.0, min(1.0, value))


@dataclass(frozen=True, slots=True)
class CartesianPoint2D:
    x: float
    y: float

    def __post_init__(self) -> None:
        _require_finite(x=self.x, y=self.y)

    @staticmethod
    def from_polar(point: "PolarPoint") -> "CartesianPoint2D":
        return CartesianPoint2D(
            point.radius * cos(point.angle),
            point.radius * sin(point.angle),
        )


@dataclass(frozen=True, slots=True)
class PolarPoint:
    radius: float
    angle: float

    def __post_init__(self) -> None:
        _require_radius(self.radius)
        _require_finite(angle=self.angle)

    @staticmethod
    def from_cartesian(point: CartesianPoint2D) -> "PolarPoint":
        return PolarPoint(hypot(point.x, point.y), atan2(point.y, point.x))


@dataclass(frozen=True, slots=True)
class CartesianPoint3D:
    x: float
    y: float
    z: float

    def __post_init__(self) -> None:
        _require_finite(x=self.x, y=self.y, z=self.z)

    @staticmethod
    def from_spherical(point: "SphericalPoint") -> "CartesianPoint3D":
        radius_xy = point.radius * sin(point.polar_angle)
        return CartesianPoint3D(
            radius_xy * cos(point.azimuth),
            radius_xy * sin(point.azimuth),
            point.radius * cos(point.polar_angle),
        )


@dataclass(frozen=True, slots=True)
class SphericalPoint:
    radius: float
    azimuth: float
    polar_angle: float

    def __post_init__(self) -> None:
        _require_radius(self.radius)
        _require_finite(azimuth=self.azimuth, polar_angle=self.polar_angle)

    @staticmethod
    def from_cartesian(point: CartesianPoint3D) -> "SphericalPoint":
        radius = hypot(point.x, point.y, point.z)
        if radius == 0.0:
            return SphericalPoint(0.0, 0.0, 0.0)
        return SphericalPoint(
            radius,
            atan2(point.y, point.x),
            acos(_clamp_unit(point.z / radius)),
        )


def cartesian_distance_2d(first: CartesianPoint2D, second: CartesianPoint2D) -> float:
    return hypot(second.x - first.x, second.y - first.y)


def polar_distance(first: PolarPoint, second: PolarPoint) -> float:
    squared_distance = (
        first.radius * first.radius
        + second.radius * second.radius
        - 2.0 * first.radius * second.radius * cos(first.angle - second.angle)
    )
    return squared_distance ** 0.5 if squared_distance > 0.0 else 0.0


def cartesian_distance_3d(first: CartesianPoint3D, second: CartesianPoint3D) -> float:
    return hypot(second.x - first.x, second.y - first.y, second.z - first.z)


def _central_angle_cosine(first: SphericalPoint, second: SphericalPoint) -> float:
    return _clamp_unit(
        sin(first.polar_angle)
        * sin(second.polar_angle)
        * cos(first.azimuth - second.azimuth)
        + cos(first.polar_angle) * cos(second.polar_angle)
    )


def spherical_chord_distance(first: SphericalPoint, second: SphericalPoint) -> float:
    central_cosine = _central_angle_cosine(first, second)
    squared_distance = (
        first.radius * first.radius
        + second.radius * second.radius
        - 2.0 * first.radius * second.radius * central_cosine
    )
    return squared_distance ** 0.5 if squared_distance > 0.0 else 0.0


def spherical_arc_distance(first: SphericalPoint, second: SphericalPoint) -> float:
    if not isclose(first.radius, second.radius, rel_tol=1e-12, abs_tol=1e-12):
        raise ValueError("arc distance requires points on the same sphere")
    return first.radius * acos(_central_angle_cosine(first, second))
