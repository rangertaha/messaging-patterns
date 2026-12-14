# Contributing

Bug reports and pull requests are welcome.

## Development

Install [uv](https://docs.astral.sh/uv/), then the dependencies:

```sh
uv sync --extra docs
```

The integration tests need RabbitMQ on localhost and are skipped without it:

```sh
docker run -d --name rabbitmq -p 5672:5672 rabbitmq:4
```

Run the same checks CI runs before opening a pull request:

```sh
uv run ruff check .
uv run ruff format --check .
for dir in basic workers pubsub routing topics rpc tests; do uv run mypy --cache-dir=/dev/null "$dir"; done
uv run pytest --cov --cov-fail-under=80
uv run sphinx-build -W -b html docs docs/_build/html
```

## Pull requests

Keep a pull request to one change, add a test for any bug it fixes, and add a
line under `## [Unreleased]` in `CHANGELOG.md` for anything a user would notice.
If you change an example, the docs pick up the code automatically, but check
that the text around it still matches.
