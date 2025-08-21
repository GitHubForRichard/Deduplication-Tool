# De-duplicate Tool

## Introduction

A Python script to deduplicate JSON records based on following rules:

- The data from the newest date should be preferred.
- Duplicate IDs count as dups. Duplicate emails count as dups. Both must be unique in our dataset. Duplicate values elsewhere do not count as dups.
- If the dates are identical the data from the record provided last in the list should be preferred.

The application should also provide a log of changes including some representation of the source record, the output record and the individual field changes (value from and value to) for each field.

## Usage

The input file can be referred to `leads.json` in the repo.

```bash
python dedup.py leads.json
```

It should generate two JSON files:

- Deduplicated JSON: A list of records without duplications.
- Log file: A list of records consisting of modified changes
