from dataclasses import dataclass
from math import pi
from random import Random
from statistics import median
from time import perf_counter
from typing import Callable, Sequence, TypeVar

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

Point = TypeVar("Point")


@dataclass(frozen=True, slots=True)
class BenchmarkResult:
    name: str
    median_seconds: float
    runs_seconds: tuple[float, ...]
    checksum: float


def _measure(
    name: str,
    pairs: Sequence[tuple[Point, Point]],
    distance: Callable[[Point, Point], float],
    repetitions: int,
) -> BenchmarkResult:
    run_times: list[float] = []
    checksum = 0.0
    for _ in range(repetitions):
        started_at = perf_counter()
        total = 0.0
        for first, second in pairs:
            total += distance(first, second)
        run_times.append(perf_counter() - started_at)
        checksum = total
    return BenchmarkResult(name, median(run_times), tuple(run_times), checksum)


def _generate_2d_pairs(
    count: int, random: Random
) -> tuple[list[tuple[PolarPoint, PolarPoint]], list[tuple[CartesianPoint2D, CartesianPoint2D]]]:
    polar_pairs = [
        (
            PolarPoint(random.uniform(0.0, 1_000.0), random.uniform(-pi, pi)),
            PolarPoint(random.uniform(0.0, 1_000.0), random.uniform(-pi, pi)),
        )
        for _ in range(count)
    ]
    cartesian_pairs = [
        (CartesianPoint2D.from_polar(first), CartesianPoint2D.from_polar(second))
        for first, second in polar_pairs
    ]
    return polar_pairs, cartesian_pairs


def _generate_3d_pairs(
    count: int, random: Random
) -> tuple[list[tuple[SphericalPoint, SphericalPoint]], list[tuple[CartesianPoint3D, CartesianPoint3D]]]:
    spherical_pairs: list[tuple[SphericalPoint, SphericalPoint]] = []
    for _ in range(count):
        radius = random.uniform(1.0, 10_000.0)
        spherical_pairs.append(
            (
                SphericalPoint(radius, random.uniform(-pi, pi), random.uniform(0.0, pi)),
                SphericalPoint(radius, random.uniform(-pi, pi), random.uniform(0.0, pi)),
            )
        )
    cartesian_pairs = [
        (CartesianPoint3D.from_spherical(first), CartesianPoint3D.from_spherical(second))
        for first, second in spherical_pairs
    ]
    return spherical_pairs, cartesian_pairs


def run_benchmarks(count: int = 100_000, repetitions: int = 7) -> list[BenchmarkResult]:
    random = Random(20260927)
    polar_pairs, cartesian_2d_pairs = _generate_2d_pairs(count, random)
    spherical_pairs, cartesian_3d_pairs = _generate_3d_pairs(count, random)

    return [
        _measure("2D: полярні координати", polar_pairs, polar_distance, repetitions),
        _measure("2D: декартові координати", cartesian_2d_pairs, cartesian_distance_2d, repetitions),
        _measure("3D: сферична хорда", spherical_pairs, spherical_chord_distance, repetitions),
        _measure("3D: сферична дуга", spherical_pairs, spherical_arc_distance, repetitions),
        _measure("3D: декартові координати", cartesian_3d_pairs, cartesian_distance_3d, repetitions),
    ]


def main() -> None:
    count = 100_000
    repetitions = 7
    results = run_benchmarks(count, repetitions)

    print(f"Кількість пар: {count:,}")
    print(f"Кількість запусків: {repetitions}")
    print("Вимірюється лише цикл обчислення відстаней.\n")
    print("| Підхід | Медіана, с | Медіана, мс | Контрольна сума |")
    print("|---|---:|---:|---:|")
    for result in results:
        print(
            f"| {result.name} | {result.median_seconds:.6f} | "
            f"{result.median_seconds * 1_000.0:.3f} | {result.checksum:.6f} |"
        )


if __name__ == "__main__":
    main()
