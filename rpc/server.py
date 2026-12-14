#!/usr/bin/env python3
"""
An RPC server that listens for requests on a queue, computes the result,
and publishes it back to the client's reply queue.
"""

__author__ = 'rangertaha <rangertaha@gmail.com>'
import logging
import threading

import pika

logging.getLogger('pika').setLevel(logging.ERROR)


class Server:
    def __init__(self, queue='rpc', host='localhost'):
        self.stopped = threading.Event()
        self.connection = pika.Connection(
            pika.ConnectionParameters(host=host),
            on_close_callback=lambda connection, reason: self.stopped.set(),
        )
        self.channel = self.connection.channel()
        # RabbitMQ 4 refuses non-exclusive queues that aren't durable.
        self.channel.queue_declare(queue=queue, durable=True)
        self.queue = queue

    @staticmethod
    def fib(n):
        a, b = 0, 1
        for _ in range(n):
            a, b = b, a + b
        return a

    def callback(self, ch, method, properties, body):
        try:
            n = int(body)
        except ValueError:
            n = -1
        if n < 0 or not properties.reply_to:
            # Left unacked, a bad request would hold the only prefetch slot
            # and the server would never get another message.
            print(f'{body!r} rejected, expected a non-negative integer and reply_to')
            ch.basic_reject(delivery_tag=method.delivery_tag, requeue=False)
            return
        print(f'fib({n}) requested')
        response = self.fib(n)
        ch.basic_publish(
            exchange='',
            routing_key=properties.reply_to,
            properties=pika.BasicProperties(correlation_id=properties.correlation_id),
            body=str(response),
        )
        ch.basic_ack(delivery_tag=method.delivery_tag)

    def serve(self):
        self.channel.basic_qos(prefetch_count=1)
        self.channel.basic_consume(queue=self.queue, on_message_callback=self.callback)
        print('Awaiting RPC requests. Press CTRL+C to exit.')
        try:
            self.stopped.wait()
        except KeyboardInterrupt:
            pass
        self.connection.close()

    def stop(self):
        self.stopped.set()


if __name__ == '__main__':
    s = Server()
    s.serve()
