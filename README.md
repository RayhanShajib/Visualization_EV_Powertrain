

https://github.com/user-attachments/assets/8732793b-1714-4fcd-a21d-f7d3da985778

# EV POWERTRAIN Visualization PROJECT

#Introduction
This project explores how an EV powertrain works and investigates ways to improve its efficiency.

#Project Goal
Understand the system, identify energy losses, establish baseline performance, and evaluate possible improvements.

#Project Details
Course: Designing and implementing data pipeline
Duration: **\_\_\_**
Supervisor: Leo & JP
Vehicle / Model: Polestar 4

#Project Scope
Charging, battery, inverter, motor, mechanical drivetrain, regenerative braking, cooling and control systems.

#Tools and Data
Software and tools:
Specifications and data sources:

#Expected Outcomes
Powertrain diagrams, a baseline model or analysis, evaluation of efficiency improvements, and documented results.

# Completed Work:

Battery - the cars main battery is a lithium-ion pack made of 110 smaller cells connected together. Cells are connected in series so the voltages add up. Each cell is about 3.7 volt makes the whole pack equivalent of 407 volt. A higher voltage means the same power can be delivered with less current which keeps cables and components smaller and cooler.
Cells = 110

- Nominal voltage = 407 V
- Total capacity = 100 kWh
- Usable capacity = 94 kWh
- DC charging (10% - 80%) = 135 kW
- DC charging(Max.) = 200 kW
- AC charging = 22 kW(Max.)
- Separate battery = 12 V (separate small battery that runs the lights, screens and charging port controls. The 407V pack does not power that directly.)
- Why is DC charging faster than AC charging- with DC the conversion from AC to DC is done in the big external charger, so the energy goes directly into the \* battery. With AC, the cars own smaller onboard charger has do the conversion, so the power is limited.
- Mathematical Calculations:
- V cell = V pack / N
  = 407V / 110
  = 3.7 V (Approx.)
- Usable Energy:
- Usable percentage = usable energy / total energy _ 100
  = 94kWh / 100kWh _ 100
  = 94%
- Reserve = 100kWh - 94kWh
  = 6kWh (this energy is reserved as buffer so that the battery life remain safe.)
- Current during Fast Charging:
- Formula: I = P / V
- Working:
- At 135kW: 135000W / 407V = 331.7A
- At 200kW: 200000W / 407V = 491.4A
- Charging Time from 10% to 80%(DC):
- Formula: Energy = (80% - 10%) \* Capacity, and t = E / P
- Energy = 0.70 \* 100kWh = 70kWh
- t = 70kWh / 135kW = 0.519h = 31.1min
- (If the usable energy is 94kWh than the approximate time is 29 minutes.)
- AC charging time from 0% to 100%(Usable Energy)
- Formula: t = E / P
  = 94kWh / 22kW
  = 4.27 Hour = 4 hour and 16 minutes
- Summary of Results:
- Voltage per cell = 3.7 V
- Usable Share / Reserve = 94% / 6kWh
- Capacity = 231Ah(Usable)
- Current at 135kW / 200kW = 332 A / 491 A
- DC charging 10-80% = Approx. 31 minute
- AC charging 0-100%(Usable) = Approx. 4 hour 16 minute

# Inverter and Motor

```text
                 Inverter and Motor

        ┌───────────────────┐
        │   HIGH-VOLTAGE    │
        │      BATTERY      │
        │                   │
        │      DC POWER     │
        └─────────┬─────────┘
                  │
                  │ 3-PHASE DC
                  ▼
        ┌───────────────────┐
        │      INVERTER     │
        │                   │
        │     DC → AC       │
        │                   │
        │  Power switches   │
        │       + PWM       │
        └─────────┬─────────┘
                  │
                  │ 3-PHASE AC
                  ▼
        ┌───────────────────┐
        │     PMSM MOTOR    │
        │                   │
        │     STATOR        │
        │       ↓           │
        │ Rotating magnetic │
        │      field        │
        │       ↓           │
        │      ROTOR        │
        │   Permanent       │
        │     magnets       │
        └─────────┬─────────┘
                  │
                  │ Rotation
                  │ + Torque
                  ▼
        ┌───────────────────┐
        │   REDUCTION GEAR  │
        └─────────┬─────────┘
                  │
                  ▼
              ┌───────┐
              │ WHEELS│
              └───────┘
                  │
                  ▼
             CAR MOVES
```

# PMSM Motor:

<img width="800" height="600" alt="oSobgcMlYnns2PwhHLF6nqvhcVGvVHhfbh0Hodj5ZTU5mGYm1gDeecdZZcUys93eUCfOfEjXwMSrGfFUcsET865axTNW5xOmsi78qyL8UE4m_cKla8eIKu_l7VZyn3wQDLIaTQXhkt7JxmiGl1x4dPfk5Yfa5UQP68lYHwckXq8" src="https://github.com/user-attachments/assets/78ff5733-6049-4b06-b3f2-3c41d61ac272" />

# Drivetrain and Regeneration (Gearbox, Differential, Braking Energy)

<img width="970" height="437" alt="Screenshot 2026-09-22 153540" src="https://github.com/user-attachments/assets/52005354-9143-4462-bd2f-300e57a57551" />
.
<img width="707" height="352" alt="Screenshot 2026-09-22 154234" src="https://github.com/user-attachments/assets/2723b456-aa3c-4fc0-95b5-97856215d381" />

## Drivetrain and regeneration — Polestar 4

```mermaid
flowchart LR
    A[Battery and inverter<br/>DC to AC] --> B[Motor<br/>343 Nm at shaft]
    B --> C[Reduction gearbox<br/>Ratio 13.8:1]
    C --> D[Differential<br/>Splits torque L/R]
    D --> E[Half-shaft and CV joint<br/>Allows suspension angle]
    E --> F[Wheel hub<br/>~4,700 Nm here]
```

### Driving: battery to wheels

1. **Battery and inverter** — DC converted to AC
2. **Motor** — spins, 343 Nm at shaft
3. **Reduction gearbox** — 13.8:1 ratio, torque × 13.8 ≈ 4,730 Nm
4. **Differential** — splits torque left/right
5. **Half-shaft and CV joint** — carries torque to each wheel, flexes with suspension
6. **Wheel hub** — ~4,700 Nm here, turns the wheel

### Regen braking: wheels to battery

1. **Wheel hub** — spun by the car's momentum
2. **Half-shaft and CV joint** — carries that rotation back
3. **Differential** — recombines rotation from both wheels
4. **Reduction gearbox** — wheel speed × 13.8 = generator speed at motor
5. **Motor** — acts as generator, produces AC
6. **Battery and inverter** — AC converted back to DC, stored in battery

### Regenerative Braking Calculation

During braking, the motor acts as a generator and converts some of the car’s kinetic energy into electricity for the battery. The remaining energy is dissipated as heat. This follows the **law of conservation of energy**.

#### Example: Stopping from 100 km/h

We use a mass of **2,375 kg** for the Polestar 4 SUV Dual motor. We assume a **5-second stop** and **70% overall energy recovery**.

**Kinetic energy:**

```text
v = 100 / 3.6 = 27.777... m/s

KE = 0.5 × m × v²
   = 0.5 × 2,375 × (100 / 3.6)²
   ≈ 916,281 J
   ≈ 0.2545 kWh
```

**Average braking power:**

```text
P_avg = KE / time
      = 916,281 / 5
      ≈ 183,256 W
      ≈ 183.3 kW
```

**Estimated energy stored in the battery:**

```text
E_battery = 0.70 × KE
          ≈ 641,397 J
          ≈ 0.1782 kWh
```

**Dissipated energy:**

```text
E_dissipated = 0.30 × KE
             ≈ 274,884 J
             ≈ 0.0764 kWh
```

**Energy balance:**

```text
Initial kinetic energy = Stored battery energy + Dissipated energy

916,281 J = 641,397 J + 274,884 J
```

This stop could recover about **0.178 kWh** under our assumptions. Actual recovery depends on battery conditions and the car’s regeneration limits. The **183.3 kW** value is total average braking power, not confirmed regenerative power.

#### Reference

[Polestar 4 SUV — Official Specifications](https://www.polestar.com/global/polestar-4-models/polestar-4-suv/specifications/).

The source provides the Dual motor curb weight. The 5-second stopping time and 70% recovery fraction are illustrative assumptions, not Polestar-published values.

# Cooling, Control and Auxiliary Power

# Cooling, Control and Auxiliary Power

The following is a conceptual engineering model. Numerical operating conditions, coolant properties, thresholds and auxiliary loads are illustrative assumptions, not measured or manufacturer-confirmed Polestar 4 values. Battery values (407 V nominal, 94 kWh usable) follow the team's baseline.

## Cooling System

Cooling transfers heat away from the battery, motors and inverters. Temperature sensors and thermal controllers regulate pumps, fans and heat exchangers to maintain suitable operating conditions.

| Component | Function |
|---|---|
| Coolant | Transfers heat |
| Electric pump | Circulates coolant |
| Radiator | Rejects heat to ambient air |
| Heat exchanger | Transfers heat between circuits |
| Temperature sensors | Monitor component temperatures |
| Thermal controller | Adjusts cooling demand |

```mermaid
flowchart LR
 R[Radiator / heat exchanger] --> P[Coolant pump]
 P --> B[Battery]
 P --> I[Inverters]
 P --> M[Motors]
 B --> R
 I --> R
 M --> R
```

This is a conceptual parallel-loop representation, not the factory plumbing layout.

### Heat loss and coolant flow

Assume 100 kW motor electrical input and 95% efficiency.

- Mechanical output = 100 × 0.95 = 95 kW
- Loss power = 100 − 95 = 5 kW
- Assuming all loss power is transferred to coolant, specific heat capacity of 3800 J/(kg K) and temperature rise of 10 K:
- Mass flow = Q / (cp × ΔT) = 5000 / (3800 × 10) = 0.132 kg/s ≈ 7.9 kg/min.

## Control System

The Vehicle Control Unit (VCU) coordinates torque requests, regenerative braking and thermal management. The Battery Management System (BMS) monitors voltage, temperature and state of charge and communicates operating limits. Local controllers execute commands and return feedback.

```mermaid
flowchart TD
 A[Accelerator and brake sensors] -.-> V[VCU]
 B[BMS and temperature sensors] -.-> V
 V -.-> I[Motor controller / inverter]
 V -.-> T[Thermal controller]
 I -.-> V
 T -.-> V
 T -.-> P[Pump and fan commands]
```

Dashed arrows represent information and commands, not traction power.

### Example Python control logic

```python
battery_temperature = 42
motor_temperature = 85

if battery_temperature > 40 or motor_temperature > 80:
    cooling_pump = "High speed"
else:
    cooling_pump = "Low speed"

print(cooling_pump)
```

The output is High speed. These thresholds are illustrative, not vehicle calibration values.

## Auxiliary Power

The DC-DC converter supplies the low-voltage bus and maintains the 12 V battery. High-voltage auxiliary loads such as the electric compressor and heater use appropriate power electronics. Pump and fan supply voltages depend on component design.

```mermaid
flowchart TD
 H[HV battery - 407 V nominal] --> D[DC-DC converter]
 H --> C[HV climate power electronics]
 C --> A[Heater and AC compressor]
 D --> L[Low-voltage bus]
 L <--> B[12 V battery]
 L --> E[Lights, displays and ECUs]
```

### Auxiliary energy baseline and optimisation

| Component | Baseline kW | Optimised kW |
|---|---:|---:|
| Cabin heating | 2.00 | 1.50 |
| Cooling pump | 0.15 | 0.10 |
| Cooling fan | 0.20 | 0.10 |
| Infotainment | 0.10 | 0.10 |
| Lights | 0.10 | 0.10 |
| Control electronics | 0.05 | 0.05 |
| Total | 2.60 | 1.95 |

For one hour, energy = power × time.

- Baseline auxiliary energy = 2.60 kWh (2.77% of usable capacity).
- Optimised auxiliary energy = 1.95 kWh.
- Saving = 0.65 kWh per hour.
- Auxiliary energy reduction = 0.65 / 2.60 × 100 = 25%.

Assuming a constant speed of 80 km/h and traction consumption of 20 kWh/100 km excluding auxiliaries:

- Baseline total consumption = 20 + 2.60 / 80 × 100 = 23.25 kWh/100 km.
- Optimised total consumption = 20 + 1.95 / 80 × 100 = 22.4375 kWh/100 km.
- Baseline theoretical range = 94 / 23.25 × 100 = 404.3 km.
- Optimised theoretical range = 94 / 22.4375 × 100 = 418.9 km.
- Theoretical improvement = 14.6 km (3.6%).

```python
capacity = 94
speed = 80
traction_consumption = 20
for name, auxiliary_power in [("Baseline", 2.6), ("Optimised", 1.95)]:
    consumption = traction_consumption + auxiliary_power / speed * 100
    driving_range = capacity / consumption * 100
    print(name, round(consumption, 2), round(driving_range, 1))
```
## Possible Efficiency Improvements

- Better control of battery temperature
- Reduce unnecessary operation of cooling pumps and fans
- Use efficient cabin heating and cooling
- Precondition the battery and cabin while connected to a charger
- Optimize auxiliary power consumption

# Polestar 4

<img width="1536" height="1024" alt="WhatsApp Image 2026-09-22 at 12 28 52" src="https://github.com/user-attachments/assets/adbcbab3-293c-4c35-b20c-f923272ea24c" />

# #Week 2 Daily

- The High-Voltage (HV) Distribution & Protection System safely channels high voltage (400V–800V DC) from the battery to power-hungry EV components while providing instant shut-off protection during faults or crashes.

1. HV Distribution System
   Power Distribution Unit (PDU) / Junction Box: Acts as the main breaker box, routing DC power from the battery to key subsystems:

- Traction Inverter & Motor: Primary high-current path.

- On-Board Charger (OBC) & DC Fast Charge Port: Charging pathways.

- Auxiliaries: DC-DC Converter (downsteps HV to 12V), Electric AC Compressor, and Cabin Heater.

- Orange Shielded Cables: Standardized color code designating lethal high-voltage lines, equipped with metallic shielding to prevent electromagnetic interference (EMI).

2. Protection & Safety Mechanisms

- [ Battery Cells ] ──► [ Pyrofuse ] ──► [ HV Contactors ] ──► [ HVIL System ] ──► [ PDU / Load ]

- HV Contactors (High-Voltage Relays): Electromagnetic switches at the positive and negative battery terminals. Controlled by the Battery Management System (BMS) to completely isolate battery voltage when the car is OFF or in an emergency.

- Pre-charge Circuit: Charges the inverter's large capacitors through a resistor first to prevent high inrush currents from welding the main contactors shut.

- Pyrofuse (Pyrotechnic Disconnect): Uses a tiny explosive charge triggered by airbag sensors to permanently blow and disconnect the battery within milliseconds during a severe collision.

- High-Voltage Interlock Loop (HVIL): A low-voltage monitoring loop running through all HV connectors. If any plug or service hatch is opened, HVIL snaps the loop and forces contactors open instantly to protect technicians.

- Insulation Monitoring Device (IMD): Continuously measures resistance between HV lines and the vehicle chassis to detect ground faults or insulation leaks, cutting power if a leak is found.

# Traction Inverter:

The traction inverter is the central power-electronic subsystem in an electric vehicle: it converts high-voltage DC from the battery into precisely modulated three-phase AC to command torque and speed in the traction motor, and reverses that energy flow during regenerative braking.

## What a traction inverter does:

- DC → AC conversion

- Torque/speed control

- Regenerative braking

- Protection & management

## Core architecture (3‑phase bridge)

A standard traction inverter uses a three‑phase bridge with six power switches (two per phase: high‑side and low‑side).

- Power stage

- Gate drivers

- DC link

- Control unit (MCU)

- Sensors & isolation

## EV Powertrain: Inverter and Motor

```text
High-Voltage Battery (DC)
        │
        ▼
   DC Link (capacitors)
        │
        ▼
┌───────────────────────┐
│    3-Phase Inverter   │  ← 6 switches (U/V/W, high/low side)
│  (SiC MOSFET / IGBT)  │
└──────────┬────────────┘
           │
           │ 3-Phase AC (PWM)
           ▼
      PMSM Motor
           │
           ▼
   Reduction Gear → Wheels
```

## Where energy is lost:

- Conduction losses: I²R losses when current flows through on‑state switches and diodes.

- Switching losses: Energy lost each time a device turns on/off; depends on switching frequency, DC bus voltage, and device type.

- Magnetic/EMI filter losses: Small losses in inductors/filters used for EMI control.

- Auxiliary losses: Gate drivers, control electronics, cooling pumps/fans powered from HV or 12 V.

loss split (design‑dependent): conduction ~40–50%, switching ~30–40%, magnetic ~5–10%, auxiliary ~5–10%

## EV Powertrain Flow

```text
[Battery 407 V DC]
        │
        ▼
   ┌─────────────┐
   │  DC Link    │
   └──────┬──────┘
          │
          ▼
   ┌───────────────────┐
   │ Traction Inverter │  ← DC → AC (drive) / AC → DC (regen)
   │  6-switch bridge  │
   │  PWM + FOC control│
   └────────┬──────────┘
            │ 3-Phase AC
            ▼
      [PMSM Motor]
            │
            ▼
 [Reduction Gear 13.8:1] → [Wheels]
```

## Differential

The differential is part of the drivetrain and transfers torque to the
left and right drive wheels.

### Main Functions

- Torque Distribution: Transfers torque to the left and right wheels.

- Different Wheel Speeds: Allows the left and right wheels to rotate at
  different speeds when the vehicle is turning.

- Straight Driving: When driving straight, the left and right wheels
  rotate at approximately the same speed.

- Cornering: During a turn, the outside wheel needs to rotate faster than
  the inside wheel because it travels a longer distance.

inside_wheel_rpm = 800
outside_wheel_rpm = 1000

differential_rpm = (inside_wheel_rpm + outside_wheel_rpm) / 2

print(differential_rpm)

# 900 RPM

### Connection in the Drivetrain

Differential → Half-shafts / CV joints → Left and Right Wheels

## Auxiliary Power

### Components

| Component               | Role                                                                                                    |
| ----------------------- | ------------------------------------------------------------------------------------------------------- |
| HV battery (400V)       | Main pack; supplies both drive motors and auxiliary systems                                             |
| DC-DC converter         | Steps 400V down to 12V so low-voltage parts of the car can run off the main pack                        |
| 12V battery (AGM, 50Ah) | Buffer keeping lights, screens, and control systems powered                                             |
| Low-voltage loads       | Lights, infotainment, displays, control electronics — draw from the 12V system                          |
| HV auxiliary loads      | AC/heater, cooling pumps and fans — draw directly from the 400V bus through their own power electronics |

### Diagram

```mermaid
flowchart TD
    A("High-voltage battery — 400 V, 100 kWh pack")
    B("HV auxiliary loads — AC/heater, cooling pumps")
    C("DC–DC step-down converter — 400 V to 12 V")
    D("Inverter (INV) — For AC/heater")
    E("Cooling pump (CP) — Battery/motor cooling")
    F("12 V battery — AGM, 50 Ah buffer")
    G("AC / heater — Cabin climate")
    H("Low-voltage loads — Lights, displays, electronics")

    A --> B
    A --> C
    B --> D
    B --> E
    D --> G
    C --> F
    F --> H
```

### Calculation

Energy used by heating = Power × Duration

`2 kW × 1 h = 2 kWh`

# Polestar EV Powertrain Diagram ( Dual Motor )
![EV Powertrain Diagram](EV_Powertrain_Diagram.jpeg)

## EV Powertrain Video ( Video )

https://github.com/user-attachments/assets/cad435d5-7da3-4280-a89a-385b8c515129


### References

- 12V battery specs: [Polestar owner's manual](https://www.polestar.com/au/manual/polestar-4-suv/2027/0ed816eed33d98cac0a8cc377bc12bc7-4797cf99d440898dc0a8cc37413638e8-8664b2fa77a7e089c0a8296870d1a409/)
- WLTP consumption, coupe (dual/rear motor): [Polestar official spec page](https://www.polestar.com/uk/polestar-4-models/polestar-4-coupe/specifications/)
- EPA consumption: [Polestar official US spec page](https://www.polestar.com/us/polestar-4/specifications/)
- WLTP consumption, SUV (dual/rear motor): [evkx.net](https://evkx.net/models/polestar/4/4_suv_dual_motor/specifications/) — third-party aggregator
