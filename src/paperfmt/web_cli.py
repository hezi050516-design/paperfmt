"""PaperFormat Web UI launcher."""

import click
from paperfmt.webui import run_web


@click.command()
@click.option("--host", default="127.0.0.1", help="Bind address")
@click.option("--port", default=7860, type=int, help="Port number")
@click.option("--no-browser", is_flag=True, help="Don't open browser")
def main(host, port, no_browser):
    """Launch PaperFormat browser-based web UI."""
    click.echo(f"PaperFormat Web UI: http://{host}:{port}")
    run_web(host=host, port=port, open_browser=not no_browser)


if __name__ == "__main__":
    main()
