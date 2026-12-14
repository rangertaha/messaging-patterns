# Routing

This routing pattern uses the **direct** exchange type along with a
**routing_key**. Consumers use this key to access the messages from the queue.

```mermaid
flowchart LR
    P([Producer]) -->|send| X{{"direct exchange"}}
    X -->|blue| Q1[["queue 1"]] --> C1([Consumer blue])
    X -->|red| Q2[["queue 2"]] --> C2([Consumer red])
    X -->|green| Q3[["queue 3"]] --> C3([Consumer green])
```

## Producer

The producer sends messages to the exchange, which in this case is of the
**direct** type. The producer also accepts an argument that is used as the
**routing_key**.

```{literalinclude} ../routing/producer.py
:language: python
```

Below, you can see that I ran the producer with **blue**, **red**, and then
**green** as a single argument. This argument is used as the **routing_key**,
which consumers will need to retrieve the corresponding message.

```console
rangertaha@coder:~/messaging-patterns/routing$ python producer.py blue
0 2014-04-22 12:08:08.657679 - Routing - blue sent
1 2014-04-22 12:08:08.657679 - Routing - blue sent
2 2014-04-22 12:08:08.657679 - Routing - blue sent
3 2014-04-22 12:08:08.657679 - Routing - blue sent
4 2014-04-22 12:08:08.657679 - Routing - blue sent
rangertaha@coder:~/messaging-patterns/routing$ python producer.py red
0 2014-04-22 12:08:12.715046 - Routing - red sent
1 2014-04-22 12:08:12.715046 - Routing - red sent
2 2014-04-22 12:08:12.715046 - Routing - red sent
3 2014-04-22 12:08:12.715046 - Routing - red sent
4 2014-04-22 12:08:12.715046 - Routing - red sent
rangertaha@coder:~/messaging-patterns/routing$ python producer.py green
0 2014-04-22 12:08:19.934197 - Routing - green sent
1 2014-04-22 12:08:19.934197 - Routing - green sent
2 2014-04-22 12:08:19.934197 - Routing - green sent
3 2014-04-22 12:08:19.934197 - Routing - green sent
4 2014-04-22 12:08:19.934197 - Routing - green sent
```

## Exchange

The exchange receives messages from the producer and routes them to queues. It
determines how to handle each message, with options to send it to a single
queue, multiple queues, or discard it entirely. The routing decision depends
on the type of exchange.

This example uses the **direct** exchange type. For clarity, I am representing
the exchange as a class.

```{literalinclude} ../routing/exchange.py
:language: python
```

## Consumers

A consumer is the application that receives messages. This consumer accepts
one argument, which is used as the **routing_key**. It then prints all
messages with that **routing_key** to the terminal.

```{literalinclude} ../routing/consumer.py
:language: python
```

In these examples, the consumer is provided with an argument that serves as
the **routing_key**. It then retrieves the messages associated with that
**routing_key**.

```console
rangertaha@coder:~/messaging-patterns/routing$ python consumer.py blue
0 2014-04-22 12:08:08.657679 - Routing - blue received
1 2014-04-22 12:08:08.657679 - Routing - blue received
2 2014-04-22 12:08:08.657679 - Routing - blue received
3 2014-04-22 12:08:08.657679 - Routing - blue received
4 2014-04-22 12:08:08.657679 - Routing - blue received
```

```console
rangertaha@coder:~/messaging-patterns/routing$ python consumer.py red
0 2014-04-22 12:08:12.715046 - Routing - red received
1 2014-04-22 12:08:12.715046 - Routing - red received
2 2014-04-22 12:08:12.715046 - Routing - red received
3 2014-04-22 12:08:12.715046 - Routing - red received
4 2014-04-22 12:08:12.715046 - Routing - red received
```

```console
rangertaha@coder:~/messaging-patterns/routing$ python consumer.py green
0 2014-04-22 12:08:19.934197 - Routing - green received
1 2014-04-22 12:08:19.934197 - Routing - green received
2 2014-04-22 12:08:19.934197 - Routing - green received
3 2014-04-22 12:08:19.934197 - Routing - green received
4 2014-04-22 12:08:19.934197 - Routing - green received
```
