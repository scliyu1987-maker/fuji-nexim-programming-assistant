# CSV placement and BOM validation example

An independent, deliberately small **educational example** for checking ordinary CSV tables before considering an SMT placement-data workflow. It is not a FUJI or Nexim product, official integration, vendor-approved format checker, or production programming tool.

This example uses only Python 3.10+ and its standard library. It reads local files and reports input-validation issues. It does **not** access equipment, contact a service, generate a JOB, interpret a machine's internal data, or claim compatibility with a machine or production file format. All included CSV data is synthetic.

## Demonstration input contract

These are example-specific column names and rules, **not** an official CAD/BOM exchange specification.

Placement CSV (single board, no panelization):

| Column | Example rule |
| --- | --- |
| `reference` | Nonempty exact text; unique in this one table |
| `x_mm`, `y_mm` | Finite base-10 numbers in millimetres; negative values allowed |
| `rotation_deg` | Finite degrees, 0 inclusive to 360 exclusive |
| `side` | Explicit `TOP` or `BOTTOM` |

BOM CSV:

| Column | Example rule |
| --- | --- |
| `reference` | Nonempty exact text; one reference per row and no duplicate reference |
| `part_number` | Nonempty exact text; different references may use the same part number |

Files must be UTF-8 CSV with a header (an optional UTF-8 byte-order mark is accepted). Column names are exact, case-sensitive and unique; additional named columns are ignored. A record must have the same number of columns as the header. Identifiers are case-sensitive and remain strings: `R001` and `R1` are not silently merged, and leading zeros are not removed. Whitespace at the start or end of an identifier is rejected rather than stripped.

This example validates the two tables independently. It does not infer coordinates, transform orientation, resolve assemblies, expand reference ranges, resolve alternative parts, check whether two product files correspond, or guarantee manufacturing readiness.

## Try the synthetic examples

From this directory:

```bash
python validate_csv.py fixtures/placements_valid.csv fixtures/bom_valid.csv
python validate_csv.py fixtures/placements_invalid.csv fixtures/bom_duplicate.csv
python -m unittest discover -s tests -v
```

The first command returns exit code **0**. The second intentionally reports duplicate references, invalid numeric fields and malformed rows and returns **1**. File/encoding or command-line errors return **2**. No input files are changed.

All checks run locally. Do not publish actual production CAD, BOM, equipment exports, customer information or credentials together with a public example.
