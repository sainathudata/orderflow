# orderflow/cli.py
import sys
import click

from .io import load_orders, write_orders
from .transform import filter_by_min_value, normalize_currency
from .validate import validate_schema, ValidationError

_SUPPORTED_CURRENCIES = ["USD", "GBP", "EUR", "CAD"]


@click.command()
@click.argument("filepath", type=click.Path(exists=True))
@click.option(
    "--min-value",
    default=0.0,
    show_default=True,
    help="Exclude orders below this amount (in source currency).",
)
@click.option(
    "--normalize-to",
    default=None,
    type=click.Choice(_SUPPORTED_CURRENCIES),
    help="Convert all amounts to this currency before writing output.",
)
@click.option(
    "--output",
    default="out.csv",
    show_default=True,
    help="Path for the output CSV file.",
)
def main(filepath: str, min_value: float, normalize_to: str | None, output: str) -> None:
    """
    Process an orders CSV file: validate, filter, optionally normalize, and write results.

    FILEPATH is the path to the input CSV file.
    """
    click.echo(f"Loading orders from {filepath} ...")
    orders = load_orders(filepath)
    click.echo(f"  Loaded {len(orders)} orders.")

    try:
        validate_schema(orders)
    except ValidationError as exc:
        click.echo(f"Validation failed:\n{exc}", err=True)
        sys.exit(1)

    orders = filter_by_min_value(orders, min_value=min_value)
    click.echo(f"  After filter (>= {min_value}): {len(orders)} orders.")

    if normalize_to:
        orders = normalize_currency(orders, target_currency=normalize_to)
        click.echo(f"  Normalized to {normalize_to}.")

    write_orders(orders, output)
    click.echo(f"Done. Wrote {len(orders)} orders to {output}.")
