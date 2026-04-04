from __future__ import annotations

from pathlib import Path


DEFAULT_BASES = [
    Path('/mnt/c/intelFPGA'),
    Path('/mnt/c/intelFPGA_lite'),
    Path('/mnt/c/altera'),
    Path('C:/intelFPGA'),
    Path('C:/intelFPGA_lite'),
    Path('C:/altera'),
]


def find_quartus_installations(configured_root: str | None = None) -> list[dict]:
    bases = []
    if configured_root:
        bases.append(Path(configured_root))
    bases.extend(DEFAULT_BASES)

    results = []
    seen_children: set[str] = set()

    for base in bases:
        if not base.exists():
            continue

        # If the base itself has a quartus subdir, treat it as the install root
        if (base / 'quartus').exists():
            children = [base]
        else:
            try:
                children = [c for c in base.iterdir() if c.is_dir()]
            except PermissionError:
                continue

        for child in children:
            key = str(child.resolve())
            if key in seen_children:
                continue
            seen_children.add(key)

            for bin_dir_name in ('bin64', 'bin'):
                bin_dir = child / 'quartus' / bin_dir_name
                quartus_sh = bin_dir / 'quartus_sh.exe'
                if bin_dir.exists():
                    results.append({
                        'root': str(child),
                        'bin_dir': str(bin_dir),
                        'quartus_sh': str(quartus_sh),
                        'exists': quartus_sh.exists(),
                    })

    return results
