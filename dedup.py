import json
import argparse
from datetime import datetime
from pathlib import Path


def parse_date(date_str):
    """Parse date safely into datetime object."""
    try:
        return datetime.fromisoformat(date_str)
    except Exception:
        return None


def get_field_changes(existing, new):
    """Get differences and changes between two records."""
    changes = []
    for field in set(existing.keys()).union(new.keys()):
        if existing.get(field) != new.get(field):
            changes.append((field, existing.get(field), new.get(field)))
    return changes


def deduplicate(records):
    if not records:
        print("No input records are found.")
        return

    seen = {}
    output = []
    logs = []

    for _, record in enumerate(records):
        record_id = record.get("_id")
        email = record.get("email")
        key = (record_id, email)

        # Check if we already saw an ID or Email
        conflict_key = None
        for existing_key in seen:
            existing_id, existing_email = existing_key
            if record_id == existing_id or email == existing_email:
                conflict_key = existing_key
                break

        if conflict_key is None:
            # Add the record to output if it is unique
            seen[key] = record
            output.append(record)
        else:
            # Choose newer or last upon conflict
            existing = seen[conflict_key]
            existing_date = parse_date(existing.get("entryDate", ""))
            new_date = parse_date(record.get("entryDate", ""))

            use_new = new_date >= existing_date

            # Prefer newer date or the most recent record
            if use_new:
                # Replace record in output
                out_index = output.index(existing)
                output[out_index] = record
                seen[conflict_key] = record

                # Log changes
                logs.append({
                    "replaced": existing,
                    "kept": record,
                    "changes": get_field_changes(existing, record)
                })
            else:
                # Keep existing, log discard
                logs.append({
                    "discarded": record,
                    "kept": existing,
                    "reason": "older date or earlier in list"
                })

    return output, logs


def main():
    parser = argparse.ArgumentParser(description="Deduplicate leads.json")
    parser.add_argument("input", help="Path to input JSON file")
    parser.add_argument("--output", default="deduped_leads.json",
                        help="Path to deduped output JSON")
    parser.add_argument("--log", default="dedup_log.json",
                        help="Path to log file")
    args = parser.parse_args()

    input_path = Path(args.input)
    with input_path.open() as f:
        records = json.load(f)
        records = records.get("leads")

    deduped, logs = deduplicate(records)

    with open(args.output, "w") as f:
        json.dump(deduped, f, indent=2)

    with open(args.log, "w") as f:
        json.dump(logs, f, indent=2)

    print(f"Output saved to {args.output}")
    print(f"Log saved to {args.log}")


if __name__ == "__main__":
    main()
