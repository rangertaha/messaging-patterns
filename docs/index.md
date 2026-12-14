# Messaging Patterns

Here are some straightforward, example-based tutorials for building basic
messaging applications using [RabbitMQ](https://www.rabbitmq.com/download.html)
and the [Pika](https://github.com/pika/pika/) Python library. Each pattern is a
small set of scripts in its own directory of the
[repository](https://github.com/rangertaha/messaging-patterns), and every page
here shows the code and what it prints when you run it.

## Requirements

* Python 3.12 or newer
* [RabbitMQ](https://www.rabbitmq.com/download.html), or run it with Docker:

```bash
docker run -d --name rabbitmq -p 5672:5672 rabbitmq:4
```

## Installation

Clone the repository and install [Pika](https://github.com/pika/pika/) with
[uv](https://docs.astral.sh/uv/):

```bash
git clone https://github.com/rangertaha/messaging-patterns.git
cd messaging-patterns
uv sync
```

Or with pip:

```bash
pip install "pika>=1.5"
```

## Usage

Run the scripts from the pattern's directory. Start one or more consumers,
each in its own terminal:

```bash
cd basic
uv run python consumer.py
```

Then run the producer in another terminal:

```bash
cd basic
uv run python producer.py
```

In the Publish/Subscribe, Routing and Topics patterns each consumer creates its
own queue when it starts, so messages sent before any consumer is running are
dropped. Press CTRL+C to stop a consumer.

```{toctree}
:caption: RabbitMQ
:maxdepth: 2

basic
workers
pubsub
routing
topics
rpc
```

```{toctree}
:caption: Brokerless
:maxdepth: 2

brokerless
```

```{toctree}
:caption: Project
:maxdepth: 1

changelog
```
