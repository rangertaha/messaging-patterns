# Basic Pattern

This is a basic pattern for sending messages using RabbitMQ as the broker. The
example consists of three components: the **Producer**, **Queue**, and
**Consumer**. The producer creates and sends messages to the queue, which
resides on the RabbitMQ server. The consumer then retrieves and processes
these messages from the queue.

```mermaid
flowchart LR
    P([Producer]) -->|send| Q[["basic"]] -->|receive| C([Consumer])
```

## Producer

A producer is the application that sends the messages. Imagine sending text
messages to your friend.

```{literalinclude} ../basic/producer.py
:language: python
```

```console
rangertaha@coder:~/messaging-patterns/basic$ python producer.py
0 2014-04-22 00:19:59.497745 - Basic - Hello World sent
1 2014-04-22 00:19:59.497745 - Basic - Hello World sent
2 2014-04-22 00:19:59.497745 - Basic - Hello World sent
3 2014-04-22 00:19:59.497745 - Basic - Hello World sent
4 2014-04-22 00:19:59.497745 - Basic - Hello World sent
```

Use the **rabbitmqctl** command line admin tool to list the queues.

```console
rangertaha@coder:~/messaging-patterns/basic$ sudo rabbitmqctl list_queues
Listing queues ...
basic	5
...done.
```

## Consumer

A consumer is the application that receives the messages. Imagine your friend
who is receiving your text messages.

```{literalinclude} ../basic/consumer.py
:language: python
```

The following is the execution and output of the consumer.py script.

```console
rangertaha@coder:~/messaging-patterns/basic$ python consumer.py
0 2014-04-22 00:19:59.497745 - Basic - Hello World received
1 2014-04-22 00:19:59.497745 - Basic - Hello World received
2 2014-04-22 00:19:59.497745 - Basic - Hello World received
3 2014-04-22 00:19:59.497745 - Basic - Hello World received
4 2014-04-22 00:19:59.497745 - Basic - Hello World received
```

## Queue

The Queue in this setup is the RabbitMQ server, which communicates using the
AMQP protocol. It receives and stores messages, allowing the consumer to pick
them up whenever it's ready. Think of it like texting a friend whose phone is
off. Your messages are held in the Queue until your friend turns their phone
back on and receives them.

```{literalinclude} ../basic/queues.py
:language: python
```
