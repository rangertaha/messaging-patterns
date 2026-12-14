# Worker

This example demonstrates a work queue, designed to distribute messages across
multiple workers. It is the next simplest pattern after a basic messaging
setup. Like before, this pattern has three components: the **Producer**,
**Queue**, and **Consumers**. The producer creates and sends messages to the
queue, which resides on the RabbitMQ server. Multiple consumers can connect to
the queue, with messages distributed evenly among them. You can add as many
consumers as needed to share the workload.

The queue is declared **durable** and messages are published as persistent, so
pending work survives a broker restart. Each worker acknowledges a message
only after processing it, and `prefetch_count=1` ensures a busy worker isn't
handed more work while others are idle.

```mermaid
flowchart LR
    P([Producer]) -->|send| Q[["work"]]
    Q -->|round robin| C1([Consumer 1])
    Q -->|round robin| C2([Consumer 2])
    Q -->|round robin| C3([Consumer 3])
```

## Producer

This producer functions just like in the previous basic example. It's the
application responsible for sending messages.

```{literalinclude} ../workers/producer.py
:language: python
```

```console
~/messaging-patterns/workers$ python producer.py
0 2014-04-22 00:10:16.946810 - Work - Hello World sent
1 2014-04-22 00:10:16.946810 - Work - Hello World sent
2 2014-04-22 00:10:16.946810 - Work - Hello World sent
3 2014-04-22 00:10:16.946810 - Work - Hello World sent
4 2014-04-22 00:10:16.946810 - Work - Hello World sent
5 2014-04-22 00:10:16.946810 - Work - Hello World sent
6 2014-04-22 00:10:16.946810 - Work - Hello World sent
7 2014-04-22 00:10:16.946810 - Work - Hello World sent
8 2014-04-22 00:10:16.946810 - Work - Hello World sent
9 2014-04-22 00:10:16.946810 - Work - Hello World sent
10 2014-04-22 00:10:16.946810 - Work - Hello World sent
11 2014-04-22 00:10:16.946810 - Work - Hello World sent
12 2014-04-22 00:10:16.946810 - Work - Hello World sent
13 2014-04-22 00:10:16.946810 - Work - Hello World sent
14 2014-04-22 00:10:16.946810 - Work - Hello World sent
```

Use the **rabbitmqctl** command line admin tool to list the queues.

```console
rangertaha@coder:~/messaging-patterns/workers$ sudo rabbitmqctl list_queues
Listing queues ...
work	15
...done.
```

## Consumers

A consumer is the application that receives messages. This consumer retrieves
a message, prints it to the terminal, waits for 1 second, acknowledges the
message, and then repeats the process.

```{literalinclude} ../workers/consumer.py
:language: python
```

Here, I'm running three separate instances of **consumer.py** in different
terminal windows. Notice that the numbers at the beginning of each line are
unique: each consumer receives a different message from the set sent by the
producer. Each consumer processes one message, waits for one second, and then
repeats the process.

```console
rangertaha@coder:~/messaging-patterns/workers$ python consumer.py
0 2014-04-22 00:10:16.946810 - Work - Hello World received
3 2014-04-22 00:10:16.946810 - Work - Hello World received
6 2014-04-22 00:10:16.946810 - Work - Hello World received
9 2014-04-22 00:10:16.946810 - Work - Hello World received
12 2014-04-22 00:10:16.946810 - Work - Hello World received
```

```console
rangertaha@coder:~/messaging-patterns/workers$ python consumer.py
1 2014-04-22 00:10:16.946810 - Work - Hello World received
4 2014-04-22 00:10:16.946810 - Work - Hello World received
7 2014-04-22 00:10:16.946810 - Work - Hello World received
10 2014-04-22 00:10:16.946810 - Work - Hello World received
13 2014-04-22 00:10:16.946810 - Work - Hello World received
```

```console
rangertaha@coder:~/messaging-patterns/workers$ python consumer.py
2 2014-04-22 00:10:16.946810 - Work - Hello World received
5 2014-04-22 00:10:16.946810 - Work - Hello World received
8 2014-04-22 00:10:16.946810 - Work - Hello World received
11 2014-04-22 00:10:16.946810 - Work - Hello World received
14 2014-04-22 00:10:16.946810 - Work - Hello World received
```

## Queue

The Queue in this setup is the RabbitMQ server, which communicates using the
AMQP protocol. It receives and stores messages, allowing the consumer to
retrieve them when ready.

```{literalinclude} ../workers/queues.py
:language: python
```
