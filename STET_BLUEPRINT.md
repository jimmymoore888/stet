# STET_BLUEPRINT.md — Complete System-Level Engineering Blueprint

**Author:** Jimmy W. Moore  
**Version:** 0.1.0-draft (2026-08-05)  
**Status:** Research architecture; unvalidated physical technology.  
**All dimensions, material grades, field strengths, and performance figures are UNVERIFIED–TEST REQUIRED unless a primary source is cited.**

---

## Table of Contents

- [A. System Boundary](#a-system-boundary)
- [B. Functional Protective Stack](#b-functional-protective-stack)
- [C. MCRS Machinery](#c-mcrs-machinery)
- [D. Sensors](#d-sensors)
- [E. AI and Control](#e-ai-and-control)
- [F. Power, EMI, and Communications](#f-power-emi-and-communications)
- [G. Materials and BOM Framework](#g-materials-and-bom-framework)
- [H. Manufacturing Machinery](#h-manufacturing-machinery)
- [I. Development Gates](#i-development-gates)
- [J. Sources and Uncertainty](#j-sources-and-uncertainty)

---

## A. System Boundary

```mermaid
flowchart TD
    subgraph EXTERNAL["External Environment"]
        THREAT["Incoming Threat-Energy\n(kinetic / thermal / blast)"]
    end

    subgraph PASSIVE["Passive Protection Stack\n(layers B1–B11)"]
        STACK["Environmental Skin → Spall Liner"]
    end

    subgraph CAPTURE["Sealed Capture Cassette"]
        CASS["Cassette Assembly"]
    end

    subgraph MCRS["MCRS Internal Logistics"]
        RAILS["Internal Rails / Guides"]
        ACT["Linear EM Actuator"]
        LOCK["Positive Mechanical Interlock\n(normally locked)"]
        BAY["Destination Bays"]
    end

    subgraph SENSORS["Sensor Suite"]
        SENS["Accel / Acoustic / Temp /\nPressure / Strain / Gas /\nPosition / Power"]
    end

    subgraph CTRL["Deterministic Safety Controller"]
        DSC["Hardware Verifier\n+ Independent Interlock"]
    end

    subgraph AI["AI Advisory Layer"]
        AI_BLOCK["Sensor Fusion / Anomaly /\nDigital-Twin / Maint. Predictor"]
    end

    subgraph POWER["Power & Comms"]
        PWR["Isolated Domains\nBackup Power\nWatchdog"]
    end

    subgraph HULL["Structural Hull"]
        HULL_BLOCK["Primary Hull\n+ Spall/Thermal Liner"]
    end

    subgraph MAINT["Maintenance & Replacement Boundary"]
        MR["Cassette Swap Interface\n(powered-off, locked)"]
    end

    THREAT -->|energy flux| PASSIVE
    PASSIVE -->|residual energy| CAPTURE
    CAPTURE -->|cassette status| SENSORS
    SENSORS -->|conditioned data| CTRL
    CTRL -->|advisory request| AI
    AI -->|recommendation only| CTRL
    CTRL -->|verified command| LOCK
    LOCK -->|allows only if verified| ACT
    ACT -->|internal move| RAILS
    RAILS --> BAY
    BAY --> MR
    PWR --> CTRL
    PWR --> ACT
    PWR --> SENSORS
    HULL_BLOCK --> PASSIVE
```

### Sub-system descriptions

| Sub-system | Role |
|---|---|
| Incoming threat-energy boundary | Defines the maximum expected energy flux; all sizing begins here. **UNVERIFIED–TEST REQUIRED** |
| Passive protection stack | Attenuates and converts threat energy before capture |
| Sealed capture cassette | Mechanically seals and contains captured energy fragments |
| MCRS internal logistics | Routes cassettes internally; all paths sealed; no external release |
| Sensors | Provide all observable state to the controller |
| Deterministic safety controller | Hardware-only verification gate; AI cannot bypass |
| AI advisory layer | Advisory recommendations only; zero direct actuator authority |
| Power and communications | Isolated, redundant; power loss → mechanical lock |
| Structural hull | Carries structural loads; contains all sub-systems |
| Maintenance/replacement boundary | Controlled cassette swap under powered-off, locked conditions |

---

## B. Functional Protective Stack

Each layer is numbered from outermost (B1) to innermost (B11).

| # | Layer | Purpose | Candidate material classes | Required properties | Interfaces | Failure modes | Qualification test | Evidence status |
|---|---|---|---|---|---|---|---|---|
| B1 | Environmental and thermal skin | Weatherproofing, UV and heat management | Polymer coatings, anodized metal, ceramic thermal barrier | Thermal stability, corrosion resistance | Adhesive bond to B2 | Delamination, thermal crazing | Environmental exposure per applicable standard | **UNVERIFIED–TEST REQUIRED** |
| B2 | Sacrificial first-contact layer | Absorbs and deforms on initial impact; replaceable | Ductile metal foams, fiber-reinforced polymer, UHMWPE fabric | High specific energy absorption, controlled crush | Mechanical attachment to B3 | Collapse, fragmentation | Dynamic crush test at representative velocity | **UNVERIFIED–TEST REQUIRED** |
| B3 | Threat-specific disruption layer | Defeats or disrupts threat geometry | Ceramics (SiC, B4C, Al2O3 classes), hardened steel classes | High hardness, fracture toughness (class ranges only) | Bonded to B2, B4 | Catastrophic shattering, debonding | Ballistic/fragment coupon test (independent accredited lab) | **UNVERIFIED–TEST REQUIRED** |
| B4 | Standoff / crush zone | Provides separation and residual-velocity reduction | Honeycomb metal, open-cell foam, corrugated composite | Energy absorption over defined stroke | Bonded to B3, B5 | Bottoming out, buckling | Quasi-static and dynamic crush to defined stroke | **UNVERIFIED–TEST REQUIRED** |
| B5 | Fragment-catching composite | Catches and decelerates secondary fragments | High-tenacity aramid or UHMWPE laminate classes | High tenacity, multi-hit capability | Bonded to B4, B6 | Perforation, delamination | Multi-hit fragment test | **UNVERIFIED–TEST REQUIRED** |
| B6 | Contained viscoelastic / self-sealing medium | Damps and distributes impulse; seals small perforations | Non-flammable viscoelastic polymer, d3o-class material | Non-flammable, self-sealing, compatible with B5/B7 | Sealed between B5 and B7 | Leakage, stiffening at low temperature | Leak test, low-temperature viscoelastic test | **UNVERIFIED–TEST REQUIRED** |
| B7 | Sealed capture cassette | Contains captured fragment/energy payload | Metal or composite pressure vessel class | Sealed integrity, burst pressure > threat impulse | Interfaces with MCRS rails (§C) | Seal failure, structural failure | Proof-pressure and leak test per §C | **UNVERIFIED–TEST REQUIRED** |
| B8 | Tension / load-distribution network | Distributes point loads across hull | High-tenacity fiber network, metallic tie-rods | Load distribution, fatigue life | Anchored to B7, B9 | Anchor failure, fatigue fracture | Tensile and fatigue coupon test | **UNVERIFIED–TEST REQUIRED** |
| B9 | Structural backing | Primary load-carrying member | High-strength metal alloy, composite laminate | Yield strength, stiffness, fatigue | Bonded/fastened to B8, B10 | Yielding, buckling | Structural static and fatigue test | **UNVERIFIED–TEST REQUIRED** |
| B10 | Spall / thermal liner | Prevents secondary fragmentation reaching hull interior | Aramid fabric, ceramic tile, intumescent layer | Spall suppression, thermal barrier | Bonded to B9 | Delamination, thermal damage | Spall test, thermal test | **UNVERIFIED–TEST REQUIRED** |
| B11 | Primary hull | Final structural containment | Metal alloy or composite monocoque | Ultimate structural integrity | All sub-systems mount to this | Penetration, yielding | Full-system structural test | **UNVERIFIED–TEST REQUIRED** |

---

## C. MCRS Machinery

All transfer paths remain internal and enclosed. **No ejection, launching, return-fire,
or external-release mechanism is specified or permitted.**

```mermaid
stateDiagram-v2
    [*] --> POWER_OFF
    POWER_OFF --> LOCKED : power_on
    LOCKED --> VERIFYING : request_move [power on]
    LOCKED --> POWER_OFF : power_off
    VERIFYING --> MOVING : verification_pass
    VERIFYING --> FAULT_LOCKED : verification_fail
    VERIFYING --> POWER_OFF : power_off
    MOVING --> LOCKED : move_complete
    MOVING --> FAULT_LOCKED : fault
    MOVING --> POWER_OFF : power_off
    FAULT_LOCKED --> LOCKED : operator_reset
    FAULT_LOCKED --> POWER_OFF : power_off
```

### C.1 Functional Requirements

| Component | Functional requirement | Evidence status |
|---|---|---|
| Standardized sealed cassette | Must accept, contain, and retain captured fragments with no external leakage; interchangeable with defined interface dimensions | **UNVERIFIED–TEST REQUIRED** |
| Ferromagnetic carrier armature | Provides magnetic coupling to linear EM actuator; mass and geometry TBD by test | **UNVERIFIED–TEST REQUIRED** |
| Protected internal rails / guides | Constrain cassette motion to single axis; all surfaces internal to hull | **UNVERIFIED–TEST REQUIRED** |
| Linear electromagnetic cassette actuator | Moves cassette along rails under deterministic controller command only; de-energized when lock is engaged | **UNVERIFIED–TEST REQUIRED** |
| Normally locked positive mechanical interlock | Defaults to locked state; requires active power AND verified command to disengage; spring or gravity return | **UNVERIFIED–TEST REQUIRED** |
| Passive brake and anti-backdrive | Prevents unintended motion on power loss; rated for full cassette mass at max rail angle | **UNVERIFIED–TEST REQUIRED** |
| Position feedback | Absolute encoder or equivalent; resolution TBD; feeds deterministic controller | **UNVERIFIED–TEST REQUIRED** |
| Destination bays | Receive and retain cassettes; indexed to known positions; isolated from external access | **UNVERIFIED–TEST REQUIRED** |
| Dynamic mass-balancing logic | Software recommendation (AI advisory) to distribute cassette mass; no autonomous actuation authority | **UNVERIFIED–TEST REQUIRED** |
| Inspection and removal interface | Accessible only when system is powered off, locked, and manually released per maintenance procedure | **UNVERIFIED–TEST REQUIRED** |

---

## D. Sensors

### D.1 Sensor table

| Sensor type | Measurand | Redundancy | Calibration requirement | Disagreement handling |
|---|---|---|---|---|
| Acceleration / vibration | Structural shock, vibration spectrum | ≥ 2 channels per axis | Pre-deployment and periodic | FAULT_LOCKED if channels disagree beyond threshold |
| Acoustic emission | Crack initiation, impact events | ≥ 2 sensors per zone | Periodic in-situ check | FAULT_LOCKED on unexplained emission pattern |
| Temperature / heat flux | Layer temperatures, thermal gradient | ≥ 2 per zone | Periodic | FAULT_LOCKED on excessive temperature or gradient |
| Absolute and differential pressure | Cassette internal pressure, ambient | ≥ 2 per cassette | Periodic | FAULT_LOCKED on anomalous pressure |
| Structural strain | Load distribution, damage indication | ≥ 2 per critical member | Periodic | FAULT_LOCKED on strain exceedance |
| Leak / smoke / gas | Seal integrity, combustion products | ≥ 1 per cassette + area detectors | Periodic | FAULT_LOCKED immediately |
| Cassette position | Absolute position on rail | ≥ 2 independent encoders | Periodic | FAULT_LOCKED on disagreement |
| Lock position | Locked / unlocked state | Dual redundant limit switches | Periodic | FAULT_LOCKED on ambiguous state |
| Power integrity | Bus voltage, current, UPS state | Continuous | N/A | Automatic power-off sequence |
| Sensor health | Self-test, watchdog, range check | Per-sensor health flags | Automatic | Missing, stale, or implausible data → FAULT_LOCKED |

### D.2 Fault rules

> **Missing, stale, contradictory, or implausible sensor data must produce `FAULT_LOCKED`.**  
> The deterministic controller must not proceed to VERIFYING or MOVING without healthy, current, consistent sensor data.

---

## E. AI and Control

### E.1 Authority chain

```
Sensors
  │
  ▼ conditioned data
State Estimation (deterministic, in controller)
  │
  ▼ state vector
AI Advisory Layer  ←── recommendation only; no direct actuator access
  │
  ▼ advisory output (non-binding)
Deterministic Safety Verifier  ←── sole gate for movement authority
  │
  ▼ verified command (or reject)
Independent Hardware Interlock  ←── physically separate from AI
  │
  ▼ (interlock open only if verifier AND hardware agree)
MCRS Actuator
```

### E.2 Permitted AI functions

| AI function | Authority level |
|---|---|
| Sensor fusion support | Advisory only |
| Damage localization | Advisory only |
| Anomaly detection | Advisory only |
| Digital-twin prediction | Advisory only |
| Thermal and pressure estimation | Advisory only |
| Remaining-life estimation | Advisory only |
| Internal mass-distribution recommendation | Advisory only |
| Predictive maintenance scheduling | Advisory only |
| Test-data analysis | Advisory only |

### E.3 AI prohibitions

AI **must never**:

- Directly energize the actuator.
- Unlock a cassette.
- Modify safety thresholds in the deterministic verifier.
- Override or bypass the deterministic verifier.
- Override or bypass the hardware interlock.
- Generate an outward-discharge command.

---

## F. Power, EMI, and Communications

| Requirement | Specification approach | Evidence status |
|---|---|---|
| Isolated power domains | Controller, actuator, sensors, and comms on separate regulated supplies with isolation barriers | **UNVERIFIED–TEST REQUIRED** |
| Backup power | UPS or supercapacitor bridge sized to execute safe-state transition on primary power loss | **UNVERIFIED–TEST REQUIRED** |
| Surge protection | Transient-voltage suppression on all external interfaces | **UNVERIFIED–TEST REQUIRED** |
| EMI filtering | Per applicable EMC standard class; shielded enclosures for controller and sensor conditioning | **UNVERIFIED–TEST REQUIRED** |
| Shielded penetrations | Conductive gaskets and filtered connectors at all hull penetrations | **UNVERIFIED–TEST REQUIRED** |
| Redundant communications | At least two independent communication paths for health telemetry; neither path has actuation authority | **UNVERIFIED–TEST REQUIRED** |
| Watchdog shutdown | Hardware watchdog that de-energizes actuator and engages mechanical lock on controller failure | **UNVERIFIED–TEST REQUIRED** |
| Mechanical safe state after total power loss | Spring or gravity return of interlock to locked position; no powered state required to maintain lock | **UNVERIFIED–TEST REQUIRED** |

---

## G. Materials and BOM Framework

> **No exact grades, thicknesses, adhesive formulations, sealant recipes, or manufacturing tolerances are specified without supporting test data.**

| Material category | Function | Candidate classes | Property requirements | Compatibility risks | Supplier cert requirement | Lot traceability | Test evidence needed | Current readiness |
|---|---|---|---|---|---|---|---|---|
| High-hardness ceramic | Threat disruption (B3) | SiC, B4C, Al2O3 classes | Hardness, fracture toughness (class ranges) | Brittle bonding interface | Cert to applicable material standard | Lot cert, CoC | Coupon ballistic test | **UNVERIFIED–TEST REQUIRED** |
| High-tenacity fiber composite | Fragment catching (B5), spall liner (B10) | Aramid, UHMWPE laminate classes | Tenacity, multi-hit performance | Moisture absorption | Cert to applicable fiber standard | Lot cert | Multi-hit fragment test | **UNVERIFIED–TEST REQUIRED** |
| Viscoelastic polymer | Energy damping (B6) | Non-flammable viscoelastic class | Non-flammability, self-sealing, temp range | Chemical compatibility with adjacent layers | Material safety data, flammability cert | Batch cert | Flammability, viscoelastic test | **UNVERIFIED–TEST REQUIRED** |
| Metal foam / honeycomb | Crush zone (B4) | Al, Ti, or steel honeycomb/foam class | Specific energy absorption, crush stroke | Corrosion at interfaces | Mill cert | Lot cert | Quasi-static and dynamic crush | **UNVERIFIED–TEST REQUIRED** |
| High-strength structural alloy | Hull (B11), backing (B9) | Steel, Al, Ti alloy classes | Yield, UTS, fatigue, weldability | Galvanic corrosion at dissimilar junctions | Mill cert to applicable standard | Heat/lot cert | Structural coupon, fatigue | **UNVERIFIED–TEST REQUIRED** |
| Ferromagnetic actuator material | MCRS carrier armature | Soft magnetic alloy class | Saturation flux density, permeability, resistivity | Eddy current heating | Magnetic material cert | Lot cert | Magnetic characterization | **UNVERIFIED–TEST REQUIRED** |
| Pressure vessel material | Cassette shell (B7) | Metal or composite pressure vessel class | Burst pressure, fatigue, leak integrity | Compatibility with captured medium | Pressure vessel material cert | Heat/lot cert | Proof pressure, burst, leak | **UNVERIFIED–TEST REQUIRED** |

---

## H. Manufacturing Machinery

> **No live-fire construction instructions or instructions for building projectile-launching equipment are provided.**

| Category | Equipment types required |
|---|---|
| CAD/CAE and configuration control | 3D CAD, FEA, CFD, PDM/PLM, revision control |
| Mechanical and thermal characterization | Universal test machine, dynamic mechanical analyzer, DSC, TGA, thermal conductivity analyzer |
| Metal processing | CNC mill/lathe/router, waterjet, laser cutter, press brake, qualified welding station (MIG/TIG/electron beam as applicable), NDT-qualified joining qualification |
| Composite processing | Fabric cutting table, manual and automated layup equipment, vacuum bagging, autoclave or heated press, out-of-autoclave oven, resin infusion equipment |
| Ceramic / module preparation | Diamond saw/grinder, controlled bonding station, inspection microscope |
| Capture medium processing | Controlled mixing system, vacuum degassing chamber, dispensing system, mold and casting equipment |
| Cassette integration | Precision alignment fixtures, sealing station, fastening torque equipment, proof-load test frame |
| Sensor and electronics integration | Soldering/wire-bonding station, calibration reference standards, ESD-safe workstation |
| Dimensional metrology | CMM, optical profilometer, calipers, gauge blocks, calibration standards |
| Nondestructive inspection | Ultrasonic (UT/PAUT), digital radiography (DR/CT), thermographic inspection |
| Environmental conditioning | Environmental chamber (temperature/humidity cycling), salt spray chamber |
| Functional and proof testing | Vibration table, pressure test stand, leak detection equipment, drop tower, low-velocity impact test rig |
| High-speed data acquisition | High-speed camera (≥ 10 000 fps class), synchronized multi-channel DAQ |
| Accredited hazardous testing | Third-party accredited ballistic, fragment, blast, or hypervelocity test facility (not self-built) |
| Production support | Production inspection station, repair tooling, fume/ventilation system, fire suppression, PPE, hazardous-material handling per applicable safety regulations |

---

## I. Development Gates

Deployment is **prohibited** until every applicable gate achieves a passing determination
from qualified independent reviewers.

| Gate | Description | Pass criterion | Status |
|---|---|---|---|
| G1 | Threat envelope approved | Threat types, energy levels, and environmental conditions formally documented and approved by qualified authority | **NOT STARTED** |
| G2 | Material characterization complete | All candidate material classes tested to required properties at lot level | **NOT STARTED** |
| G3 | Simulation assumptions verified | FEA/CFD model assumptions validated against physical coupon data | **NOT STARTED** |
| G4 | Coupon testing passed | Individual layer coupons pass defined qualification tests | **NOT STARTED** |
| G5 | Subpanel testing passed | Multi-layer subassemblies pass integrated coupon tests | **NOT STARTED** |
| G6 | Integrated unmanned article passed | Full-system article (no personnel) passes representative non-hazardous tests | **NOT STARTED** |
| G7 | Independent hazardous testing passed | Accredited third-party facility confirms performance against threat envelope | **NOT STARTED** |
| G8 | Production process qualified | Manufacturing process repeatability demonstrated; process qualification record complete | **NOT STARTED** |
| G9 | Regulatory/certification review complete | All applicable regulatory and certification bodies have reviewed and approved | **NOT STARTED** |
| G10 | Deployment authorization issued | Qualified authority issues written deployment authorization based on all gate records | **NOT STARTED** |

---

## J. Sources and Uncertainty

### J.1 Methodology

- Primary or official sources only.
- AI-generated content is **not** experimental evidence; none is cited as such here.
- Every claim is classified as one of: **Verified fact** (source cited), **Engineering inference** (stated as such), **Hypothesis** (stated as such), or **Unknown** (marked **UNVERIFIED–TEST REQUIRED**).

### J.2 Source table

| # | Source | Type | Access date | Used to support |
|---|---|---|---|---|
| S1 | Zukas, J.A. et al., *Impact Dynamics*, Wiley, 1982 | Peer-reviewed text | N/A (print) | Engineering inference for kinetic energy capture concept |
| S2 | National Institute of Justice, NIJ Standard–0101.06, *Ballistic Resistance of Body Armor*, 2008. https://www.ojp.gov/pdffiles1/nij/223054.pdf | Official standard | 2026-08-05 | Engineering inference for threat categorization framework |
| S3 | ASTM E1300 and related ASTM standards (structural glazing) | Official standard | 2026-08-05 | Engineering inference for structural qualification approach |
| S4 | MIL-STD-810H, *Environmental Engineering Considerations and Laboratory Tests*, 2019 | Official US DoD standard | 2026-08-05 | Engineering inference for environmental test methodology |
| S5 | IEC 61508, *Functional Safety of E/E/PE Safety-related Systems* | International standard | 2026-08-05 | Engineering inference for deterministic safety controller architecture |
| S6 | Python Software Foundation, Python 3.11 documentation. https://docs.python.org/3.11/ | Official documentation | 2026-08-05 | Verified fact: standard library used in stet.py |

### J.3 Requirements-to-evidence traceability matrix

| Requirement | Traceability | Evidence class |
|---|---|---|
| Energy law E_T = E_C + E_D + E_H + E_R | Conservation of energy (physics) | Engineering inference |
| E_R ≤ E_safe | Safety margin principle | Engineering inference |
| No outward discharge | Design constraint enforced in code | Verified (code review) |
| Power loss → lock | Fail-safe design principle (IEC 61508 §S5) | Engineering inference |
| AI advisory authority only | Design constraint, enforced in architecture | Engineering inference |
| All performance values | No experimental data exists | **UNVERIFIED–TEST REQUIRED** |
| All material grades and dimensions | No test data exists | **UNVERIFIED–TEST REQUIRED** |
| All layer thicknesses | No test data exists | **UNVERIFIED–TEST REQUIRED** |
| All field strengths | No test data exists | **UNVERIFIED–TEST REQUIRED** |
| Certification results | No certification process has been conducted | **NOT STARTED** |
