# Topics

The topic pattern uses a **topic** exchange to route messages based on
wildcard matches between the routing key and the patterns used to bind the
queues. Routing keys are dot-separated words, such as `kern.critical` or
`app.info`. Consumers bind their queues with patterns where `*` matches
exactly one word and `#` matches zero or more words.

```mermaid
flowchart LR
    P([Producer]) -->|kern.critical| X{{"topic exchange"}}
    X -->|"kern.*"| Q1[["queue 1"]] --> C1([Consumer kern.*])
    X -->|"*.critical"| Q2[["queue 2"]] --> C2([Consumer *.critical])
    X -->|"#"| Q3[["queue 3"]] --> C3([Consumer #])
```

## Producer

The producer sends messages to a **topic** exchange. It accepts one argument,
the topic, which is used as the **routing_key**.

```{literalinclude} ../topics/producer.py
:language: python
```

```console
rangertaha@coder:~/messaging-patterns/topics$ python producer.py kern.critical
0 2014-04-22 13:01:10.223344 - Topics - kern.critical sent
1 2014-04-22 13:01:10.223344 - Topics - kern.critical sent
2 2014-04-22 13:01:10.223344 - Topics - kern.critical sent
3 2014-04-22 13:01:10.223344 - Topics - kern.critical sent
4 2014-04-22 13:01:10.223344 - Topics - kern.critical sent
```

## Consumers

A consumer accepts one or more binding patterns and receives every message
whose topic matches one of them.

```{literalinclude} ../topics/consumer.py
:language: python
```

This consumer receives every message on any `kern` topic, while a consumer
bound with `"*.critical"` would receive critical messages from any facility,
and `"#"` receives everything.

```console
rangertaha@coder:~/messaging-patterns/topics$ python consumer.py "kern.*"
0 2014-04-22 13:01:10.223344 - Topics - kern.critical received
1 2014-04-22 13:01:10.223344 - Topics - kern.critical received
2 2014-04-22 13:01:10.223344 - Topics - kern.critical received
3 2014-04-22 13:01:10.223344 - Topics - kern.critical received
4 2014-04-22 13:01:10.223344 - Topics - kern.critical received
```
