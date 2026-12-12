# Research context and design decisions

Phone-to-drone sensing is distinct from drone-to-drone (D2D) coordination and drone-to-ground (D2G) delivery. Four drones collect RSSI, timestamps and position; CIR/CSI and LOS/NLOS confidence are optional only when available. The ground station performs localization and classification in the initial design.

## Protocol comparison
| Protocol | Role | Strength | Limitation |
|---|---|---|---|
| TCP | Transport | Ordered reliable stream | Retransmission delay |
| UDP | Transport | Low overhead, datagrams | No built-in delivery guarantee |
| QUIC | Transport over UDP | Encrypted reliable multiplexed streams | Complexity |
| MQTT | Messaging over TCP | Broker-based pub/sub, QoS | Broker availability |
| CoAP | Application, commonly UDP | Lightweight, confirmable messages | Coordination needs extra logic |
| DDS | Distributed middleware, commonly RTPS/UDP | Brokerless discovery and QoS | Discovery/configuration overhead |
| WebSocket | Application, typically TCP | Bidirectional browser updates | Client/server dependence |

A: UDP for fresh position updates, MQTT QoS 1 for detections; easiest baseline. Add application acknowledgments for critical UDP data. B: DDS for decentralized coordination and configurable reliability; bridge to MQTT if needed. C: CoAP for constrained devices, QUIC for secure streams with a defined application framing, WebSocket for dashboard; more integration effort.

## Topology independent of messaging
MQTT does not require multi-hop. Single-hop: drone directly reaches ground access point and broker. Multi-hop: drone reaches broker through forwarding nodes, e.g. IEEE 802.11s/HWMP. Relays need not run MQTT brokers. Prefer direct links when suitable, otherwise select an available relay path; persist data when no path exists. Mesh hardware/driver support must be tested. A broker is software that forwards publications to subscribers; Mosquitto on the ground laptop is the proposed initial broker.

## Seven ideas
1. Cooperative detection sharing: exchange measurements and positions; preserve distinct receiver readings.
2. Multi-hop mesh: extend coverage via relays; compare path recovery and overhead.
3. Dynamic leader: select by normalized battery, connectivity and ground-link quality; handle leader failure.
4. AI relay selection: compare learned routing against conventional baselines; reward delivery and penalize delay/energy.
5. Cooperative repositioning: improve localization geometry while maintaining connectivity and safe separation.
6. Wi-Fi/LoRa hybrid: high-rate primary and compact backup alerts; check radio regulations and hardware weight.
7. Store, carry and forward: persistent queues, unique IDs, expiry and end-to-end acknowledgments.

## Integration
Separate sensing and communication interfaces where possible; monitor mode and station mode may conflict. Test self-interference. MAVLink supplies flight telemetry, not mesh routing. Synchronize clocks and match measurements to the same packet/window. MQTT QoS 1 can duplicate messages; deduplicate by detection ID and acknowledge durable ingestion at the application level. Authenticate and encrypt links. Avoid assuming internet access.

## Standards
- TCP RFC 9293; UDP RFC 768; QUIC RFC 9000; CoAP RFC 7252; WebSocket RFC 6455: https://www.rfc-editor.org/
- MQTT 5: https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html
- DDS: https://www.omg.org/spec/DDS/
- MAVLink: https://mavlink.io/en/
