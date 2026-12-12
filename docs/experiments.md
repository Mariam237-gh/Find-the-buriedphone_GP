# Experimental plan
GP-1: literature review, protocol baseline, architecture, preliminary simulation. GP-2: hardware integration, mobility, mesh recovery, optional intelligent routing.

Compare custom UDP, CoAP/UDP and DDS/UDP using identical application payload, offered load, network conditions and reliability requirements. Compare TCP, UDP and QUIC separately with equivalent application semantics. Hold MQTT constant when comparing topology. Test direct links, relay paths, leader loss, partition, reconnection and mobility. Use multiple seeds and report uncertainty.

Metrics: unique delivered messages / generated messages, end-to-end delay (synchronized clocks), p50/p95 latency, bytes on wire, throughput, recovery time, energy measured or explicitly modeled, localization error with missing measurements. Record duplicates and stale data separately. No benchmark results yet.

Tools: Python sockets, Mosquitto/Paho, DDS implementation, CoAP library, ns-3 for wireless models, PX4 SITL for movement. Verify tool and radio compatibility first.
