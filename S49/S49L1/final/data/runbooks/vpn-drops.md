---
id: RB-NET-001
title: VPN drops every few minutes
category: network
---
## Symptoms
Users on the corporate VPN are disconnected every 5 to 15 minutes; reconnecting works for a while.

## Diagnosis
1. Check the gateway dashboard for vpn-gw-02: tunnel resets and IKE rekey errors.
2. Compare the client idle timeout with the gateway dead-peer-detection timer.

## Remediation
Restart the VPN gateway service on vpn-gw-02 during a quiet window.
Restarting a production gateway needs a normal change request (risk: low, no CAB for low risk).
Afterwards ask two affected users to confirm a stable session for 30 minutes.
