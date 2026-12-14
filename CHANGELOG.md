# Changelog

All notable changes to this project are documented here. The format is based
on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

## [0.1.0] - 2026-12-13

### Changed

- Requires Python 3.12 or newer and pika 1.5. The project is managed with uv
  through `pyproject.toml` and `uv.lock`, which replace `requirements.txt`.
- The examples use `pika.Connection` instead of the deprecated
  `BlockingConnection`. Consumers and the RPC server stop cleanly on CTRL+C.
- `rpc.Client.call()` takes an optional `timeout` and raises `TimeoutError`
  when no reply arrives in time.
- The tutorial moved from the README to a Sphinx site on GitHub Pages that
  includes the code straight from the example scripts.

### Fixed

- The RPC server stalled after a non-integer request, which stayed unacked in
  its only prefetch slot. Bad requests are now rejected.
- An RPC request sent before the server was running was dropped and the client
  waited forever. The client now declares the `rpc` queue too.
- RabbitMQ 4 refused the `basic` and `rpc` queues because they were transient
  and not exclusive. Both are now durable.

### Added

- Unit tests and RabbitMQ integration tests, CI, CodeQL and Dependabot.

[Unreleased]: https://github.com/rangertaha/messaging-patterns/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/rangertaha/messaging-patterns/releases/tag/v0.1.0
