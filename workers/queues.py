#!/usr/bin/env python3
"""
A durable work queue that distributes messages across multiple workers.
Messages are persisted and acknowledged so no work is lost if a worker dies.
"""

__author__ = 'rangertaha <rangertaha@gmail.com>'
import logging
import threading

import pika

logging.getLogger('pika').setLevel(logging.ERROR)


class Queue:
    def __init__(self, queue='work', host='localhost'):
        self.stopped = threading.Event()
        self.connection = pika.Connection(
            pika.ConnectionParameters(host=host),
            on_close_callback=lambda connection, reason: self.stopped.set(),
        )
        self.channel = self.connection.channel()
        self.channel.queue_declare(queue=queue, durable=True)
        self.queue = queue

    def send(self, msg):
        self.channel.basic_publish(
            exchange='',
            routing_key=self.queue,
            body=msg,
            properties=pika.BasicProperties(delivery_mode=pika.DeliveryMode.Persistent),
        )

    def receive(self):
        # Only hand a worker one message at a time; the next message is
        # dispatched after the previous one is acknowledged.
        self.channel.basic_qos(prefetch_count=1)
        self.channel.basic_consume(queue=self.queue, on_message_callback=self.callback)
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
