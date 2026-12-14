# Publish/Subscribe

The publish/subscribe pattern enables a message to be delivered to multiple
consumers, unlike the worker pattern. Here, the producer sends messages
directly to an exchange, which then applies its rules to distribute the
messages to multiple consumers.

```mermaid
flowchart LR
    P([Producer]) -->|send| X{{"fanout exchange"}}
    X --> Q1[["queue 1"]] --> C1([Consumer 1])
    X --> Q2[["queue 2"]] --> C2([Consumer 2])
    X --> Q3[["queue 3"]] --> C3([Consumer 3])
```

## Producer

The producer sends messages to the exchange. Same as in the basic example.

```{literalinclude} ../pubsub/producer.py
:language: python
```

```console
rangertaha@coder:~/messaging-patterns/pubsub$ python producer.py
0 2014-04-22 09:39:16.483488 - Pub/Sub - Hello World sent
1 2014-04-22 09:39:16.483488 - Pub/Sub - Hello World sent
2 2014-04-22 09:39:16.483488 - Pub/Sub - Hello World sent
3 2014-04-22 09:39:16.483488 - Pub/Sub - Hello World sent
4 2014-04-22 09:39:16.483488 - Pub/Sub - Hello World sent
```

## Exchange

The producer doesn't send messages directly to a queue; instead, it sends them
to an exchange. The exchange receives messages from producers and decides how
to route them, either by delivering them to one or more queues or by discarding
them. This routing behavior depends on the type of exchange. The available
exchange types are: **direct**, **topic**, **headers** and **fanout**.

```console
rangertaha@coder:~/messaging-patterns/pubsub$ sudo rabbitmqctl list_exchanges
Listing exchanges ...
	direct
amq.direct	direct
amq.fanout	fanout
amq.headers	headers
amq.match	headers
amq.rabbitmq.log	topic
amq.rabbitmq.trace	topic
amq.topic	topic
...done.
```

In terms of learning and clarification, I am representing the exchange as a
class.

```{literalinclude} ../pubsub/exchange.py
:language: python
```

## Consumers

Each consumer declares its own exclusive queue and binds it to the exchange,
so every consumer receives a copy of every message.

```{literalinclude} ../pubsub/consumer.py
:language: python
```

Here, I'm running three separate instances of **consumer.py** in different
terminals. Notice that every consumer receives a copy of every message sent by
the producer.

```console
rangertaha@coder:~/messaging-patterns/pubsub$ python consumer.py
0 2014-04-22 09:39:16.483488 - Pub/Sub - Hello World received
1 2014-04-22 09:39:16.483488 - Pub/Sub - Hello World received
2 2014-04-22 09:39:16.483488 - Pub/Sub - Hello World received
3 2014-04-22 09:39:16.483488 - Pub/Sub - Hello World received
4 2014-04-22 09:39:16.483488 - Pub/Sub - Hello World received
```

```console
rangertaha@coder:~/messaging-patterns/pubsub$ python consumer.py
0 2014-04-22 09:39:16.483488 - Pub/Sub - Hello World received
1 2014-04-22 09:39:16.483488 - Pub/Sub - Hello World received
2 2014-04-22 09:39:16.483488 - Pub/Sub - Hello World received
3 2014-04-22 09:39:16.483488 - Pub/Sub - Hello World received
4 2014-04-22 09:39:16.483488 - Pub/Sub - Hello World received
```

## Queue

The Queue is the RabbitMQ server, which uses AMQP for communication. It
receives and stores messages, allowing the consumer to retrieve them when
ready. In this pattern each consumer binds its own exclusive queue to the
exchange, so the base class no longer declares a named queue.

```{literalinclude} ../pubsub/queues.py
:language: python
```
