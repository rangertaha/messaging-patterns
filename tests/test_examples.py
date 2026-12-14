"""Unit tests against a mocked pika connection."""

from unittest import mock

import pika
import pytest
from conftest import load, run_script

DELIVER = mock.Mock(delivery_tag=7)


def test_basic_producer_sends_to_basic_queue(channel):
    producer = load('basic', 'producer')
    p = producer.Producer()
    channel.queue_declare.assert_called_once_with(queue='basic', durable=True)
    p.send('hello')
    channel.basic_publish.assert_called_once_with(
        exchange='', routing_key='basic', body='hello'
    )


def test_basic_consumer_receives_with_auto_ack(connection, channel, capsys):
    consumer = load('basic', 'consumer')
    c = consumer.Consumer()
    c.stop()
    c.receive()
    channel.basic_consume.assert_called_once_with(
        queue='basic', on_message_callback=c.callback, auto_ack=True
    )
    connection.close.assert_called_once_with()
    c.callback(channel, DELIVER, None, b'hi')
    assert capsys.readouterr().out == 'hi received\n'


@pytest.mark.parametrize(
    'pattern', ['basic', 'workers', 'pubsub', 'routing', 'topics', 'rpc']
)
def test_receive_returns_when_the_connection_closes(pattern, monkeypatch):
    # The close callback is how a dropped connection ends the wait in receive().
    factory = mock.MagicMock(name='Connection')
    monkeypatch.setattr(pika, 'Connection', factory)
    module = load(pattern, 'server' if pattern == 'rpc' else 'queues')
    q = module.Server() if pattern == 'rpc' else module.Queue()
    on_close = factory.call_args.kwargs['on_close_callback']
    on_close(factory.return_value, Exception('connection lost'))
    assert q.stopped.is_set()


def test_base_queue_has_no_callback(connection):
    queues = load('basic', 'queues')
    with pytest.raises(NotImplementedError):
        queues.Queue().callback(None, None, None, b'')


@pytest.mark.parametrize(
    ('pattern', 'count'), [('basic', 5), ('workers', 15), ('pubsub', 5)]
)
def test_producer_scripts(pattern, count, connection, channel, capsys):
    run_script(pattern, 'producer.py')
    assert channel.basic_publish.call_count == count
    assert capsys.readouterr().out.count(' sent\n') == count
    connection.close.assert_called_once_with()


def test_workers_queue_is_durable_and_messages_persistent(channel):
    producer = load('workers', 'producer')
    p = producer.Producer()
    channel.queue_declare.assert_called_once_with(queue='work', durable=True)
    p.send('job')
    props = channel.basic_publish.call_args.kwargs['properties']
    assert props.delivery_mode == pika.DeliveryMode.Persistent.value


def test_workers_consumer_prefetches_one_and_acks(channel, monkeypatch, capsys):
    consumer = load('workers', 'consumer')
    monkeypatch.setattr(consumer, 'time', mock.Mock())
    c = consumer.Consumer()
    c.stop()
    c.receive()
    channel.basic_qos.assert_called_once_with(prefetch_count=1)
    channel.basic_consume.assert_called_once_with(
        queue='work', on_message_callback=c.callback
    )
    c.callback(channel, DELIVER, None, b'job')
    channel.basic_ack.assert_called_once_with(delivery_tag=7)
    assert capsys.readouterr().out == 'job received\n'


def test_pubsub_uses_fanout_exchange(channel):
    producer, consumer = load('pubsub', 'producer', 'consumer')
    p = producer.Producer()
    channel.exchange_declare.assert_called_with(
        exchange='exchange-001', exchange_type='fanout'
    )
    p.send('news')
    channel.basic_publish.assert_called_once_with(
        exchange='exchange-001', routing_key='', body='news'
    )
    c = consumer.Consumer()
    channel.queue_declare.assert_called_once_with(queue='', exclusive=True)
    channel.queue_bind.assert_called_once_with(
        exchange='exchange-001', queue='amq.gen-test'
    )
    assert c.queue == 'amq.gen-test'


def test_routing_binds_with_routing_key(channel):
    producer, consumer = load('routing', 'producer', 'consumer')
    consumer.Consumer('blue')
    channel.exchange_declare.assert_called_with(
        exchange='exchange_001', exchange_type='direct'
    )
    channel.queue_bind.assert_called_once_with(
        exchange='exchange_001', queue='amq.gen-test', routing_key='blue'
    )
    producer.Producer('red').send('msg')
    channel.basic_publish.assert_called_once_with(
        exchange='exchange_001', routing_key='red', body='msg'
    )


def test_topics_binds_every_pattern(channel):
    producer, consumer = load('topics', 'producer', 'consumer')
    consumer.Consumer(['kern.*', '*.critical'])
    channel.exchange_declare.assert_called_with(
        exchange='exchange_002', exchange_type='topic'
    )
    assert [c.kwargs['routing_key'] for c in channel.queue_bind.call_args_list] == [
        'kern.*',
        '*.critical',
    ]
    producer.Producer('kern.critical').send('msg')
    channel.basic_publish.assert_called_once_with(
        exchange='exchange_002', routing_key='kern.critical', body='msg'
    )


@pytest.mark.parametrize('pattern', ['routing', 'topics'])
@pytest.mark.parametrize('script', ['producer.py', 'consumer.py'])
def test_scripts_need_an_argument(pattern, script, connection):
    with pytest.raises(SystemExit, match='usage'):
        run_script(pattern, script)


@pytest.mark.parametrize(('pattern', 'arg'), [('routing', 'blue'), ('topics', 'a.b')])
def test_keyed_producer_scripts(pattern, arg, channel, capsys):
    run_script(pattern, 'producer.py', arg)
    keys = {c.kwargs['routing_key'] for c in channel.basic_publish.call_args_list}
    assert keys == {arg}
    assert capsys.readouterr().out.count(' sent\n') == 5


@pytest.mark.parametrize(
    ('pattern', 'args'),
    [
        ('basic', ()),
        ('workers', ()),
        ('pubsub', ()),
        ('routing', ('blue',)),
        ('topics', ('kern.*', '#')),
    ],
)
def test_consumer_scripts_close_on_ctrl_c(pattern, args, connection, channel, ctrl_c):
    run_script(pattern, 'consumer.py', *args)
    channel.basic_consume.assert_called_once()
    connection.close.assert_called_once_with()


@pytest.mark.parametrize(
    ('pattern', 'args'),
    [('pubsub', ()), ('routing', ('blue',)), ('topics', ('kern.*',))],
)
def test_exchange_consumers_print_and_close(pattern, args, connection, capsys):
    consumer = load(pattern, 'consumer')
    c = consumer.Consumer(*args)
    c.callback(None, DELIVER, None, b'hi')
    assert capsys.readouterr().out == 'hi received\n'
    c.close()
    connection.close.assert_called_once_with()


def test_workers_close(connection):
    consumer = load('workers', 'consumer')
    consumer.Consumer().close()
    connection.close.assert_called_once_with()


@pytest.mark.parametrize(
    ('n', 'expected'), [(0, 0), (1, 1), (2, 1), (10, 55), (30, 832040)]
)
def test_fib(n, expected):
    server = load('rpc', 'server')
    assert server.Server.fib(n) == expected


def test_rpc_server_replies_with_correlation_id(channel, capsys):
    server = load('rpc', 'server')
    s = server.Server()
    props = pika.BasicProperties(reply_to='amq.gen-reply', correlation_id='abc')
    s.callback(channel, DELIVER, props, b'10')
    kwargs = channel.basic_publish.call_args.kwargs
    assert kwargs['routing_key'] == 'amq.gen-reply'
    assert kwargs['properties'].correlation_id == 'abc'
    assert kwargs['body'] == '55'
    channel.basic_ack.assert_called_once_with(delivery_tag=7)
    assert capsys.readouterr().out == 'fib(10) requested\n'


@pytest.mark.parametrize('body', [b'abc', b'', b'-3', b'1.5'])
def test_rpc_server_rejects_invalid_requests(body, channel):
    server = load('rpc', 'server')
    s = server.Server()
    props = pika.BasicProperties(reply_to='amq.gen-reply', correlation_id='abc')
    s.callback(channel, DELIVER, props, body)
    channel.basic_reject.assert_called_once_with(delivery_tag=7, requeue=False)
    channel.basic_publish.assert_not_called()
    channel.basic_ack.assert_not_called()


def test_rpc_server_rejects_requests_without_reply_to(channel):
    server = load('rpc', 'server')
    s = server.Server()
    s.callback(channel, DELIVER, pika.BasicProperties(), b'10')
    channel.basic_reject.assert_called_once_with(delivery_tag=7, requeue=False)
    channel.basic_publish.assert_not_called()


def test_rpc_server_serve(connection, channel, ctrl_c, capsys):
    run_script('rpc', 'server.py')
    channel.queue_declare.assert_called_once_with(queue='rpc', durable=True)
    channel.basic_qos.assert_called_once_with(prefetch_count=1)
    channel.basic_consume.assert_called_once()
    connection.close.assert_called_once_with()
    assert 'Awaiting RPC requests' in capsys.readouterr().out


def test_rpc_client_declares_request_queue(channel):
    client = load('rpc', 'client')
    client.Client()
    assert mock.call(queue='rpc', durable=True) in channel.queue_declare.call_args_list


def _reply_with(channel, *replies):
    """Answer each publish with the next (correlation_id, body) reply."""
    pending = list(replies)

    def publish(exchange, routing_key, properties, body):
        on_response = channel.basic_consume.call_args.kwargs['on_message_callback']
        for cid, reply in pending:
            props = pika.BasicProperties(
                correlation_id=cid or properties.correlation_id
            )
            on_response(channel, DELIVER, props, reply)

    channel.basic_publish.side_effect = publish


def test_rpc_client_call(channel):
    client = load('rpc', 'client')
    c = client.Client()
    _reply_with(channel, ('other', b'1'), (None, b'55'))
    assert c.call(10) == 55
    kwargs = channel.basic_publish.call_args.kwargs
    assert kwargs['routing_key'] == 'rpc'
    assert kwargs['body'] == '10'
    assert kwargs['properties'].reply_to == 'amq.gen-test'
    assert kwargs['properties'].correlation_id == c.corr_id


def test_rpc_client_ignores_other_replies(channel):
    client = load('rpc', 'client')
    c = client.Client()
    _reply_with(channel, ('other', b'1'))
    with pytest.raises(TimeoutError, match=r'fib\(10\)'):
        c.call(10, timeout=0.01)


def test_rpc_client_script(connection, channel, capsys):
    _reply_with(channel, (None, b'832040'))
    run_script('rpc', 'client.py', '30')
    assert capsys.readouterr().out == 'fib(30) requested\nfib(30) = 832040 received\n'
    connection.close.assert_called_once_with()
