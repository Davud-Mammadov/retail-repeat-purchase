# Data access

Run `python python/prepare.py` from the repository root. The script downloads [Online Retail](https://archive.ics.uci.edu/dataset/352/online+retail) by Daqing Chen (UCI, 2015), [DOI](https://doi.org/10.24432/C5BW33), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The original ZIP goes to `data/raw/retail.zip`. The script verifies SHA-256 before opening the workbook in memory. If the release changes, review the new version before changing the digest. For an offline run place the same ZIP at this path.

Filtered, normalized CSVs go to `data/processed/`. Keep both directories local. Only aggregated derivatives are distributed in reports and visuals. See the [dictionary](../docs/dictionary.md) for changes, scope and units.
