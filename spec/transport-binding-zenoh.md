# ZMeta over Zenoh (informative transport binding)

Status: proposed, informative. It changes nothing in the locked v1.0 kernel.

ZMeta is transport-agnostic. This document says how to carry ZMeta events on a Zenoh
fabric so that independent implementations interoperate: where events are published,
how the payload is labelled, where refusals go, and which Zenoh settings fit each event
class. A deployment may choose different values; when it does, it states them.

## 1. Key expressions

ZMeta defines no topic names. This binding recommends one layout under a deployment-chosen
root `<root>`:

```
<root>/zmeta/<class>/<platform_id>/<producer>
```

- `<class>` is the event type in lower case without `_event`: `observation`, `inference`,
  `fusion`, `state`, `command`, `system`.
- `<platform_id>` and `<producer>` are the event's `source.platform_id` and
  `source.producer`, with any character outside `[A-Za-z0-9._-]` replaced by `_`.

A subscriber that wants every track subscribes to `<root>/zmeta/state/**`; one that wants a
single producer's observations subscribes to `<root>/zmeta/observation/*/<producer>`.
A deployment must not let any one subscription match the whole keyspace by accident, so it
gives broad reads (`<root>/zmeta/**`) only to named identities.

The key expression carries no authority. A receiver never treats the key as proof of who
published the event (section 5).

## 2. Payload and encoding

- One Zenoh sample carries one ZMeta event.
- JSON events use the Zenoh encoding `application/json` with the schema suffix `zmeta-1.0`
  (or `zmeta-1.1` for the 1.1 lane). CBOR, compact CBOR and protobuf use
  `application/cbor` or `application/protobuf` with the same suffix.
- A receiver decodes and validates the event exactly as it would from any other transport.
  Encoding creates no authority (the semantics contract's rule).

## 3. Refusals

A gateway or consumer that refuses an event publishes the resulting `SYSTEM_EVENT`
diagnostic (`SCHEMA_VIOLATION` and its reason code, naming the refused `event_id`) on

```
<root>/zmeta/system/<gateway platform_id>/<gateway producer>
```

with the refused event's original key in `metrics.refused_key`. A Zenoh fabric has no broker
to report a drop, so without this a refused event vanishes at both ends; with it, an operator
can subscribe to refusals like any other stream.

## 4. Zenoh settings by class

| Class | Reliability | Congestion control | Priority | Storage |
|---|---|---|---|---|
| observation | best effort for high-rate modalities, reliable otherwise | drop | data | optional, short |
| inference | reliable | drop | data | optional |
| fusion | reliable | drop | data high | optional |
| state | reliable | drop | interactive high | latest value per `track_id`, expiring at `valid_for_ms` |
| command | reliable | drop | real time | none; receipts arrive as `TASK_ACK` system events |
| system | reliable | drop | interactive low | latest health per producer |

`block` congestion control is not recommended for any class: one slow subscriber can then
hold a router's delivery to every subscriber. A sender that must not lose a command relies on
the `TASK_ACK` receipt and re-sends, not on blocking.

A state storage answers a late joiner's query (`get <root>/zmeta/state/**`) with the current
picture, so a new screen does not wait for every track's next update.

## 5. Identity

The producer's identity comes from the transport: on a Zenoh fabric with mutual TLS, the
certificate the peer presented. A gateway that admits events checks that `source.producer`
(or `source.platform_id`, as the deployment declares) is one the presenting identity may
emit, and refuses the event otherwise with the policy reason code. Access rules on the
fabric decide who may publish under each `<platform_id>/<producer>`; the event's own fields
never grant that.

## 6. Time

The event's `event.ts` and `timing_quality` are authoritative. The Zenoh sample timestamp,
when the fabric adds one, records transport order only and is never copied into the event.

## 7. Profiles at boundaries

A link that carries only profile L or M is served by a gateway that subscribes to profile H
inside, projects each event to the link's profile, and publishes under the link's own root.
The canonical events inside are never thinned.

## 8. Conformance

An implementation of this binding passes the release's must-pass and must-fail vectors when
they are published as Zenoh samples under the layout in section 1 and received by a
subscriber that validates them, and publishes one refusal per must-fail vector under
section 3.
