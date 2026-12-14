import importlib
import os
import runpy
import sys
import threading
from pathlib import Path
from unittest import mock

import pika
import pytest
from pika.exceptions import AMQPConnectionError

ROOT = Path(__file__).resolve().parent.parent

# Every pattern directory has its own copy of these modules, so they are
# dropped from sys.modules before loading a different pattern.
EXAMPLE_MODULES = ('queues', 'exchange', 'producer', 'consumer', 'client', 'server')


def _purge():
    for name in EXAMPLE_MODULES:
        sys.modules.pop(name, None)


def load(pattern, *modules):
    """Import modules from one pattern directory, the way the scripts see them."""
    _purge()
    sys.path.insert(0, str(ROOT / pattern))
    try:
        loaded = tuple(importlib.import_module(name) for name in modules)
    finally:
        sys.path.remove(str(ROOT / pattern))
    return loaded[0] if len(loaded) == 1 else loaded


def run_script(pattern, script, *args):
    """Run a script as __main__ from its own directory with the given argv."""
    _purge()
    path = ROOT / pattern / script
    with mock.patch.object(sys, 'argv', [str(path), *args]):
        sys.path.insert(0, str(path.parent))
        try:
            runpy.run_path(str(path), run_name='__main__')
        finally:
            sys.path.remove(str(path.parent))
            _purge()


@pytest.fixture
def connection(monkeypatch):
    """Replace pika.Connection with a mock and return the connection."""
    conn = mock.MagicMock(name='Connection()')
    channel = conn.channel.return_value
    channel.queue_declare.return_value.method.queue = 'amq.gen-test'
    factory = mock.MagicMock(name='Connection', return_value=conn)
    monkeypatch.setattr(pika, 'Connection', factory)
    return conn


@pytest.fixture
def ctrl_c(monkeypatch):
    """Make the consumers' wait end as if CTRL+C was pressed."""

    def interrupt(self, timeout=None):
        raise KeyboardInterrupt

    monkeypatch.setattr(threading.Event, 'wait', interrupt)


@pytest.fixture
def channel(connection):
    return connection.channel.return_value


@pytest.fixture(scope='session')
def broker():
    """Skip without RabbitMQ on localhost, or fail if RABBITMQ_REQUIRED is set."""
    try:
        conn = pika.Connection(pika.ConnectionParameters(host='localhost'))
    except (AMQPConnectionError, TimeoutError):
        if os.environ.get('RABBITMQ_REQUIRED'):
            raise
        pytest.skip('RabbitMQ is not running on localhost')
    conn.close()


@pytest.fixture
def admin(broker):
    """A separate channel for setting up and inspecting broker state."""
    conn = pika.Connection(pika.ConnectionParameters(host='localhost'))
    yield conn.channel()
    conn.close()


def consume(consumer, count, timeout=5.0):
    """Run consumer.receive() until count messages arrive or timeout passes."""
    received = []
    original = consumer.callback

    def collect(ch, method, properties, body):
        original(ch, method, properties, body)
        received.append((body.decode(), properties))
        if len(received) >= count:
            consumer.stop()

    consumer.callback = collect
    timer = threading.Timer(timeout, consumer.stop)
    timer.daemon = True
    timer.start()
    consumer.receive()
    timer.cancel()
    return received
