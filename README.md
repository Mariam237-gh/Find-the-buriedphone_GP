# Find the Buried Phone | UAV Communication
GP-1 research workspace for a four-drone search and rescue system. All architectures are proposals, not validated flight systems.

## Documents
- [Protocol comparison](docs/GP1_Protocol_Comparison.pdf): TCP, UDP, QUIC, MQTT, CoAP, DDS, WebSocket.
- [Expanded architecture proposal](docs/GP1_Communication_Architecture_Expanded.pdf): three candidate stacks, topology and design rationale.
- [Seven D2D research ideas](docs/GP1_Drone_to_Drone_Communication_Proposal.pdf).
- [Research notes and decisions](docs/research.md).
- [Instructor discussion in Franco](docs/discussion.md).
- [Experiment plan](docs/experiments.md).

## Candidate architectures
| Option | D2D | D2G | Dashboard |
|---|---|---|---|
| A (baseline) | Custom UDP messages | MQTT/TCP | Optional |
| B | DDS/RTPS over UDP | MQTT/TCP | Optional |
| C | CoAP/UDP | Application over QUIC | WebSocket |

## Start here
Review the PDFs, agree on requirements, then run the illustrative topology model:

```sh
python examples/topology.py
```

This is a graph demonstration, not a wireless or protocol benchmark. No external packages required. Keep real victim identifiers, credentials and raw private captures out of Git. Use authorized test phones only.
