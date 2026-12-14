"""End-to-end tests against a real RabbitMQ broker on localhost."""

import threading
import time

import pika
import pytest
from conftest import consume, load

pytestmark = [pytest.mark.integration, pytest.mark.usefixtures('broker')]


def test_basic(admin):
    admin.queue_declare(queue='basic', durable=True)
    admin.queue_purge(queue='basic')
    producer, consumer = load('basic', 'producer', 'consumer')
    p = producer.Producer()
    for i in range(3):
        p.send(f'message {i}')
    p.close()

    c = consumer.Consumer()
    received = consume(c, 3)
    c.close()
    assert [body for body, _ in received] == ['message 0', 'message 1', 'message 2']


def test_workers_share_the_queue(admin):
    admin.queue_declare(queue='work', durable=True)
    admin.queue_purge(queue='work')
    producer, consumer = load('workers', 'producer', 'consumer')
    workers = [consumer.Consumer(), consumer.Consumer()]
    received: list[list[tuple[str, pika.BasicProperties]]] = [[], []]
    lock = threading.Lock()

    def collect(i, original):
        def callback(ch, method, properties, body):
            original(ch, method, properties, body)
            with lock:
                received[i].append((body.decode(), properties))
                if sum(map(len, received)) == 4:
                    for w in workers:
                        w.stop()

        return callback

    for i, w in enumerate(workers):
        w.callback = collect(i, w.callback)
    threads = [threading.Thread(target=w.receive, daemon=True) for w in workers]
    for t in threads:
        t.start()

    deadline = time.monotonic() + 5
    while admin.queue_declare(queue='work', passive=True).method.consumer_count < 2:
        assert time.monotonic() < deadline, 'workers did not start consuming'
        time.sleep(0.05)

    p = producer.Producer()
    for i in range(4):
        p.send(f'job {i}')
    p.close()
    for t in threads:
        t.join(timeout=15)
    assert not any(t.is_alive() for t in threads)

    jobs = received[0] + received[1]
    assert all(received), 'every worker should get some of the jobs'
    assert sorted(body for body, _ in jobs) == ['job 0', 'job 1', 'job 2', 'job 3']
    assert {props.delivery_mode for _, props in jobs} == {
        pika.DeliveryMode.Persistent.value
    }
    assert admin.queue_declare(queue='work', passive=True).method.message_count == 0


def test_pubsub_delivers_to_every_consumer():
    producer, consumer = load('pubsub', 'producer', 'consumer')
    first, second = consumer.Consumer(), consumer.Consumer()
    p = producer.Producer()
    for i in range(2):
        p.send(f'news {i}')
    p.close()

    for c in (first, second):
        assert [body for body, _ in consume(c, 2)] == ['news 0', 'news 1']
        c.close()


def test_routing_delivers_by_key():
    producer, consumer = load('routing', 'producer', 'consumer')
    blue, red = consumer.Consumer('blue'), consumer.Consumer('red')
    p = producer.Producer('blue')
    p.send('for blue')
    p.close()

    assert [body for body, _ in consume(blue, 1)] == ['for blue']
    assert consume(red, 1, timeout=1) == []
    blue.close()
    red.close()


def test_topics_match_wildcards():
    producer, consumer = load('topics', 'producer', 'consumer')
    kern = consumer.Consumer(['kern.*'])
    critical = consumer.Consumer(['*.critical'])
    app = consumer.Consumer(['app.#'])
    p = producer.Producer('kern.critical')
    p.send('disk failed')
    p.close()

    assert [body for body, _ in consume(kern, 1)] == ['disk failed']
    assert [body for body, _ in consume(critical, 1)] == ['disk failed']
    assert consume(app, 1, timeout=1) == []
    for c in (kern, critical, app):
        c.close()


@pytest.fixture
def rpc(admin):
    """Yield the client module and a function that starts a server in a thread."""
    admin.queue_delete(queue='rpc')
    client, server = load('rpc', 'client', 'server')
    running = []

    def start():
        s = server.Server()
        thread = threading.Thread(target=s.serve, daemon=True)
        thread.start()
        running.append((s, thread))

    yield client, start
    for s, thread in running:
        s.stop()
        thread.join(timeout=5)
        assert not thread.is_alive()


def test_rpc(rpc):
    client, start = rpc
    start()
    c = client.Client()
    assert c.call(30, timeout=5) == 832040
    assert c.call(10, timeout=5) == 55
    c.close()


def test_rpc_request_before_server_starts(rpc):
    client, start = rpc
    c = client.Client()
    timer = threading.Timer(0.5, start)
    timer.start()
    try:
        assert c.call(10, timeout=5) == 55
    finally:
        timer.join()
    c.close()


def wait_for_messages(admin, queue, count, timeout=5.0):
    deadline = time.monotonic() + timeout
    while admin.queue_declare(queue=queue, passive=True).method.message_count != count:
        assert time.monotonic() < deadline, f'{queue} never had {count} messages'
        time.sleep(0.05)


def test_rpc_server_survives_bad_request(rpc, admin):
    client, start = rpc
    admin.queue_declare(queue='rpc', durable=True)
    admin.basic_publish(exchange='', routing_key='rpc', body='not a number')
    wait_for_messages(admin, 'rpc', 1)
    start()
    c = client.Client()
    assert c.call(5, timeout=5) == 5
    wait_for_messages(admin, 'rpc', 0)
    c.close()
