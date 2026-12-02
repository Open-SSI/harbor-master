"""Extract source-style radial Cu2 observables from a two-atom extxyz trajectory."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
from pathlib import Path


ENERGY = re.compile(r"(?:^|\s)energy=([^\s]+)")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def extract(source: Path) -> list[dict[str, float]]:
    lines = source.read_text().splitlines()
    rows = []
    cursor = 0
    while cursor < len(lines):
        atom_count = int(lines[cursor].strip())
        if atom_count != 2:
            raise ValueError(f"frame {len(rows)} has {atom_count} atoms, expected two")
        header = lines[cursor + 1]
        energy_match = ENERGY.search(header)
        if energy_match is None:
            raise ValueError(f"frame {len(rows)} has no energy field")
        atoms = []
        for line in lines[cursor + 2 : cursor + 2 + atom_count]:
            fields = line.split()
            if len(fields) < 7:
                raise ValueError(f"frame {len(rows)} has an incomplete atom row")
            if fields[0] != "Cu":
                raise ValueError(f"frame {len(rows)} contains non-Cu species")
            values = [float(value) for value in fields[1:7]]
            if not all(math.isfinite(value) for value in values):
                raise ValueError(f"frame {len(rows)} contains non-finite coordinates or forces")
            atoms.append(values)
        pos_1, pos_2 = atoms[0][:3], atoms[1][:3]
        force_2 = atoms[1][3:]
        vector = [pos_2[i] - pos_1[i] for i in range(3)]
        radius = math.sqrt(sum(component * component for component in vector))
        energy = float(energy_match.group(1))
        radial_force = sum(vector[i] * force_2[i] for i in range(3)) / radius
        if not math.isfinite(energy) or not math.isfinite(radial_force):
            raise ValueError(f"frame {len(rows)} contains non-finite energy or force")
        rows.append({
            "distance_angstrom": radius,
            "energy_eV": energy,
            "radial_force_eV_per_angstrom": radial_force,
        })
        cursor += atom_count + 2
    return rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    args = parser.parse_args()
    rows = extract(args.input)
    if len(rows) != 618:
        raise ValueError(f"expected 618 frames from the pinned Cu source grid, got {len(rows)}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows({key: format(value, ".17g") for key, value in row.items()} for row in rows)
    receipt = {
        "schema_version": 1,
        "artifact": "derived-cu2/curve.csv",
        "extraction": "two-atom extxyz; distance=norm(pos_2-pos_1); radial_force=dot(unit_bond, force_on_atom_2)",
        "source_harbor_artifact": "CuCu.extxyz",
        "source_harbor_artifact_sha256": sha256(args.input),
        "source_model": "MACE-MP(M)",
        "checkpoint_sha256": "01bfe22100139f424713cf921144e5509cbe353d67aa9fa1be9c6e1e0ed35845",
        "npoints": len(rows),
        "distance_min_angstrom": min(row["distance_angstrom"] for row in rows),
        "distance_max_angstrom": max(row["distance_angstrom"] for row in rows),
        "energy_min_eV": min(row["energy_eV"] for row in rows),
        "energy_max_eV": max(row["energy_eV"] for row in rows),
        "radial_force_min_eV_per_angstrom": min(row["radial_force_eV_per_angstrom"] for row in rows),
        "radial_force_max_eV_per_angstrom": max(row["radial_force_eV_per_angstrom"] for row in rows),
        "curve_csv_sha256": sha256(args.output),
    }
    args.receipt.parent.mkdir(parents=True, exist_ok=True)
    args.receipt.write_text(json.dumps(receipt, indent=2) + "\n")


if __name__ == "__main__":
    main()
