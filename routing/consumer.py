#!/usr/bin/env python3
"""
A consumer is a user application that receives messages.
"""
__author__ = 'rangertaha <rangertaha@gmail.com>'
import sys

from exchange import Exchange


class Consumer(Exchange):
    def __init__(self, routing):
        Exchange.__init__(self, exchange='exchange_001',
                          exchange_type='direct')
        self.routing = routing
        self.bind()

    def bind(self):
        result = self.channel.queue_declare(queue='', exclusive=True)
        self.channel.queue_bind(exchange=self.exchange,
                                queue=result.method.queue,
                                routing_key=self.routing)
        self.queue = result.method.queue

    def callback(self, ch, method, properties, body):
        print(f'{body.decode()} received')


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(f'usage: {sys.argv[0]} <routing_key>')
    p = Consumer(sys.argv[1])
    p.receive()
