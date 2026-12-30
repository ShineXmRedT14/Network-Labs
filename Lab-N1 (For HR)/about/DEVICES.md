# High-Availability Enterprise Network Topology (GNS3)

This project demonstrates a fault-tolerant, segmented enterprise/home lab network built in **GNS3**, featuring **MikroTik** routers and **OpenWrt** switches. The topology implements Layer 2 loop prevention, VLAN segmentation, and Layer 3 gateway redundancy.

---

## Architecture Overview

### 1. Core / Routing Layer (MikroTik)
* **Nodes:** `MikroTik-RM` (Master Router) & `MikroTik-B` (Backup Router)
* **Gateway Redundancy (VRRP):** Configured with **VRID 10** (for VLAN 10) and **VRID 20** (for VLAN 20) over a dedicated sync/heartbeat link (`e0`) between `MikroTik-RM` and `MikroTik-B` to ensure seamless failover.
* **Inter-VLAN Routing & DHCP:** Manages unrestricted Layer 3 routing between `192.168.1.0/24` and `192.168.2.0/24` (default forward policy without inter-VLAN firewall filtering) and dynamically assigns IP addresses via DHCP.

### 2. Distribution / Access Layer (OpenWrt)
* **Nodes:** `OpenWrt-Switch-1` & `OpenWrt-Switch-2`
* **VLAN Segmentation:**
  * **VLAN 10 (`192.168.1.0/24`):** Assigned to `OpenWrt-Switch-1` (Virtual Gateway: `192.168.1.1`).
  * **VLAN 20 (`192.168.2.0/24`):** Assigned to `OpenWrt-Switch-2` (Virtual Gateway: `192.168.2.1`).
* **Loop Prevention (RSTP):** Rapid Spanning Tree Protocol is enabled across redundant uplinks (`e0`/`e1` on switches to `e1`/`e2` on routers) to prevent Layer 2 broadcast storms while maintaining physical link redundancy.

### 3. End Devices (VPCS)
* **VLAN 10 Clients:** `TV`, `Camera`
* **VLAN 20 Clients:** `PC1`, `PC2`, `POCO-M5`, `iPhone-11-Pro`, `Motorola`, `Xiaomi`

---

## IP Addressing & VRRP Table

| Role / Interface | VLAN 10 (`192.168.1.0/24`) | VLAN 20 (`192.168.2.0/24`) | Notes |
| :--- | :--- | :--- | :--- |
| **VRRP Virtual IP (VIP)** | `192.168.1.1/32` | `192.168.2.1/32` | **VRID 10** / **VRID 20** (Default Gateways) |
| **MikroTik-RM (Master)** | `192.168.1.2/24` | `192.168.2.2/24` | Primary active physical router |
| **MikroTik-B (Backup)** | `192.168.1.3/24` | `192.168.2.3/24` | Standby physical router |
| **End Clients (DHCP)** | `192.168.1.x/24` | `192.168.2.x/24` | Dynamically assigned via DHCP |

---

## Implemented Features & Verification

* **Dynamic IP Allocation (DHCP):** Verified on end nodes (e.g., `TV` successfully leased `192.168.1.150/24` with VRRP gateway `192.168.1.1`).
* **Inter-VLAN Connectivity:** Verified via ICMP `ping` and `traceroute` between VLAN 10 (`192.168.1.150`) and VLAN 20 (`192.168.2.150`), showing traffic passing through the active Master physical interface (`192.168.1.2`).
* **High Availability:** Dual-homed uplinks from each OpenWrt switch to both MikroTik routers eliminate single points of failure at both the link and router levels.