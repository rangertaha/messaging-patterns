#!/usr/bin/env python3
"""
A queue is a buffer that stores messages
"""

__author__ = 'rangertaha <rangertaha@gmail.com>'
import logging
import threading

import pika

logging.getLogger('pika').setLevel(logging.ERROR)


class Queue:
    def __init__(self, queue='queue', host='localhost'):
        self.stopped = threading.Event()
        self.connection = pika.Connection(
            pika.ConnectionParameters(host=host),
            on_close_callback=lambda connection, reason: self.stopped.set(),
        )
        self.channel = self.connection.channel()
        # RabbitMQ 4 refuses non-exclusive queues that aren't durable.
        self.channel.queue_declare(queue=queue, durable=True)
        self.queue = queue

    def send(self, msg):
        self.channel.basic_publish(exchange='', routing_key=self.queue, body=msg)

    def receive(self):
        self.channel.basic_consume(
            queue=self.queue, on_message_callback=self.callback, auto_ack=True
        )
        # Messages arrive on pika's own thread; wait for stop() or CTRL+C.
        try:
            self.stopped.wait()
        except KeyboardInterrupt:
            pass
        self.close()

    def stop(self):
        self.stopped.set()

    def callback(self, ch, method, properties, body):
        raise NotImplementedError

    def close(self):
        self.connection.close()
