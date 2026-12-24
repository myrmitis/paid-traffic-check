"""Click Ledger: reconcile one USD campaign. No network, uploads or output files."""
import argparse
import csv
import re
import sys
from datetime import date
from pathlib import Path

COLUMNS = "date ad_spend reported_conversions orders internal_orders receipts internal_receipts fees direct_costs".split()


def amount(raw, field):
    if field in ("orders", "internal_orders"):
        if not re.fullmatch(r"[0-9]{1,8}", raw):
            raise ValueError(f"{field}: enter a non-negative whole number (up to 8 digits)")
        return int(raw)
    if not re.fullmatch(r"[0-9]{1,9}(?:\.[0-9]{1,2})?", raw):
        raise ValueError(f"{field}: enter a non-negative number (up to 9 digits and 2 decimals)")
    whole, _, fraction = raw.partition(".")
    return int(whole) * 100 + int(fraction.ljust(2, "0"))


def parse(row):
    if len(row) != len(COLUMNS):
        raise ValueError("use exactly nine columns, without thousands separators")
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", row[0]):
        raise ValueError("use a YYYY-MM-DD date")
    try:
        day = date.fromisoformat(row[0])
    except ValueError:
        raise ValueError("enter a valid calendar date") from None
    values = {field: amount(v, field) for field, v in zip(COLUMNS[1:], row[1:])}
    orders, internal = values["orders"], values["internal_orders"]
    sales, excluded = values["receipts"], values["internal_receipts"]
    if internal > orders or excluded > sales:
        raise ValueError("internal orders and receipts cannot exceed their totals")
    if (not internal and excluded) or (orders == internal and sales > excluded):
        raise ValueError("match receipts to orders in the same group")
    return day, values


def read_totals(handle):
    reader = csv.reader(handle, strict=True)
    if next(reader, None) != COLUMNS:
        raise ValueError("use the exact nine-column header in demo/campaign.csv")
    days = set()
    totals = dict.fromkeys(COLUMNS[1:], 0)
    for row in reader:
        try:
            day, values = parse(row)
            if day in days:
                raise ValueError("combine duplicate dates into one daily row")
        except ValueError as exc:
            raise ValueError(f"line {reader.line_num}: {exc}") from None
        days.add(day)
        for field, value in values.items():
            totals[field] += value
    if not days:
        raise ValueError("include at least one closed day")
    if (max(days) - min(days)).days + 1 != len(days):
        raise ValueError("missing dates: supply every day, using zero only for a known zero")
    return min(days), max(days), totals


def decimal(n):
    whole, fraction = divmod(abs(n), 100)
    return ("-" if n < 0 else "") + f"{whole:,}.{fraction:02d}"


def report(start, end, t):
    spend = t["ad_spend"]
    outside = t["orders"] - t["internal_orders"]
    receipts = t["receipts"] - t["internal_receipts"]
    available = receipts - t["fees"] - t["direct_costs"]
    net = available - spend

    def ratio(cents):
        return decimal((cents * 100 + spend // 2) // spend) + "x" if spend else "n/a"

    lines = [
        f"Click Ledger | {start} to {end} | USD",
        f"Reported conversions: {decimal(t['reported_conversions'])}",
        f"Matched orders: {t['orders']:,} | Internal: {t['internal_orders']:,} | Outside: {outside:,}",
        f"Receipts: {decimal(t['receipts'])} | Internal: {decimal(t['internal_receipts'])} | Outside: {decimal(receipts)}",
        f"Revenue / ad spend: {ratio(t['receipts'])} all | {ratio(receipts)} outside",
        f"Fees: {decimal(t['fees'])} | Other direct costs: {decimal(t['direct_costs'])}",
        f"Before ads: {decimal(available)} | Ads: {decimal(spend)}",
        f"After ads, before overhead: {decimal(net)} USD",
    ]
    if not outside:
        lines.append("No outside orders. Check attribution before estimating a cost per order.")
    else:
        lines.append(f"Ad cost per outside order: {decimal((spend + outside // 2) // outside)} USD")
        if available <= 0:
            lines.append("No positive contribution for ads. Check the costs and refunds first.")
        else:
            lines.append(f"Break-even ad cost per outside order: {decimal(available // outside)} USD (rounded down)")
            if spend:
                minimum = (spend * outside + available - 1) // available
                lines.append(f"Outside orders to cover ads at this mix: {minimum:,} total (not a forecast)")
    if not spend:
        lines.append("No ad spend. Revenue / ad spend is undefined.")
    if t["reported_conversions"] != outside * 100:
        lines.append("Credits differ from outside orders. Check dates, refunds and exclusions before blaming tracking.")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path, help="daily totals, as in demo/campaign.csv")
    path = parser.parse_args().csv_file
    try:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            print(report(*read_totals(handle)))
    except (OSError, UnicodeError, csv.Error):
        print("Cannot read input. Check the file and use UTF-8, comma-separated columns and valid quoting.", file=sys.stderr)
        return 2
    except ValueError as exc:
        print(f"Check your data: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
