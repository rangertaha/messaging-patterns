# Remote Procedure Call (RPC)

The RPC pattern uses messaging to run a function on a remote server and wait
for the result. The client publishes a request carrying two properties:
`reply_to`, an exclusive callback queue where it expects the answer, and
`correlation_id`, a unique id used to match the response to the request. The
server processes the request and publishes the result back to the `reply_to`
queue with the same `correlation_id`.

```mermaid
sequenceDiagram
    participant C as Client
    participant RQ as rpc queue
    participant S as Server
    participant CQ as callback queue
    C->>RQ: fib(30) [reply_to, correlation_id]
    RQ->>S: fib(30)
    S->>CQ: 832040 [correlation_id]
    CQ->>C: 832040
```

## Server

The server listens on the `rpc` queue, computes Fibonacci numbers, and replies
to each request.

```{literalinclude} ../rpc/server.py
:language: python
```

## Client

The client sends the number to compute and blocks until the response with the
matching `correlation_id` arrives on its callback queue.

```{literalinclude} ../rpc/client.py
:language: python
```

Run the server in one terminal and the client in another:

```console
rangertaha@coder:~/messaging-patterns/rpc$ python server.py
Awaiting RPC requests. Press CTRL+C to exit.
fib(30) requested
```

```console
rangertaha@coder:~/messaging-patterns/rpc$ python client.py 30
fib(30) requested
fib(30) = 832040 received
```
