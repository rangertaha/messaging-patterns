# Example Messaging Patterns

[![CI](https://github.com/rangertaha/messaging-patterns/actions/workflows/ci.yml/badge.svg)](https://github.com/rangertaha/messaging-patterns/actions/workflows/ci.yml)
[![Coverage](https://img.shields.io/endpoint?url=https://rangertaha.github.io/messaging-patterns/coverage.json)](https://github.com/rangertaha/messaging-patterns/actions/workflows/pages.yml)
[![Python](https://img.shields.io/badge/python-3.12%20%7C%203.13%20%7C%203.14-blue)](https://github.com/rangertaha/messaging-patterns/blob/master/pyproject.toml)
[![Docs](https://img.shields.io/badge/docs-GitHub%20Pages-blue)](https://rangertaha.github.io/messaging-patterns/)
[![License](https://img.shields.io/github/license/rangertaha/messaging-patterns)](LICENSE)

Here are some straightforward, example-based tutorials for building basic
messaging applications using [RabbitMQ](https://www.rabbitmq.com/download.html)
and the [Pika](https://github.com/pika/pika/) Python library.

The full tutorial, with diagrams, the code and its output for every pattern, is
at **https://rangertaha.github.io/messaging-patterns/**.

* [Basic](https://rangertaha.github.io/messaging-patterns/basic.html): a producer sends messages to a queue and a consumer reads them
* [Worker](https://rangertaha.github.io/messaging-patterns/workers.html): a durable work queue shared by several workers
* [Publish/Subscribe](https://rangertaha.github.io/messaging-patterns/pubsub.html): a fanout exchange delivers every message to every consumer
* [Routing](https://rangertaha.github.io/messaging-patterns/routing.html): a direct exchange delivers messages by routing key
* [Topics](https://rangertaha.github.io/messaging-patterns/topics.html): a topic exchange matches routing keys against wildcard patterns
* [RPC](https://rangertaha.github.io/messaging-patterns/rpc.html): request/reply with `reply_to` and `correlation_id`
* [Brokerless patterns](https://rangertaha.github.io/messaging-patterns/brokerless.html): the same ideas with ZeroMQ and nanomsg

## Requirements

* Python 3.12 or newer
* [RabbitMQ](https://www.rabbitmq.com/download.html), or run it with Docker:

```bash
docker run -d --name rabbitmq -p 5672:5672 rabbitmq:4
```

## Installation

Clone the repo and install [Pika](https://github.com/pika/pika/) with
[uv](https://docs.astral.sh/uv/):

```bash
git clone https://github.com/rangertaha/messaging-patterns.git
cd messaging-patterns
uv sync
```

Or with pip: `pip install "pika>=1.5"`.

## Usage

Each pattern lives in its own directory. Run the scripts from there, starting
the consumers first, each in its own terminal, then the producer in another:

```bash
cd routing
uv run python consumer.py blue
```

```bash
cd routing
uv run python producer.py blue
```

Press CTRL+C to stop a consumer.

## Tests

The unit tests mock the broker. The integration tests run every pattern
against RabbitMQ on localhost and are skipped when it isn't running.

```bash
uv run pytest --cov
```
