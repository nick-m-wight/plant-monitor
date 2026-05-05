# Power Budget — Honest Math

**Per your preference, here's the best/worst/middle case for whether this system is solar-viable.**

## Energy consumed per day

Cycle = wake → connect WiFi → read sensors → publish MQTT → sleep, every 15 minutes.

| Phase | Current | Duration | Energy per cycle |
|---|---|---|---|
| Wake + WiFi connect | ~120 mA | 4 s | 0.133 mAh |
| Sensor read + publish | ~80 mA | 2 s | 0.044 mAh |
| Deep sleep | ~0.05 mA (XIAO S3 typical) | 15 min | 0.013 mAh |
| **Per cycle** | | | **~0.19 mAh** |

96 cycles per day × 0.19 mAh = **~18 mAh/day consumed**

## Energy harvested per day

Two 3V 200mA panels in series → ~6V × 200mA peak = **1.2W theoretical**.

Through a TP4056 (linear, no MPPT):
- Charging happens only when input voltage > battery voltage + ~0.4V
- Linear charger drops the extra voltage as heat → ~50–60% efficiency at 6V→4.0V conversion
- Effective charging current at peak sun: ~120 mA into the battery

| Scenario | Equivalent peak sun hours | Useful charge into battery |
|---|---|---|
| Sunny direct sun | 4 h | ~480 mAh/day |
| Partly cloudy | 2 h | ~240 mAh/day |
| Heavy overcast | 0.5 h | ~60 mAh/day |
| Indoor near window | ~0.2 h | ~25 mAh/day |

## Verdict: Best / Middle / Worst

**Best case** — direct outdoor sun, summer:
- Harvest 480 mAh/day, consume 18 mAh/day → 26x surplus
- Battery stays full forever, system runs indefinitely

**Middle case** — typical mixed weather, partial shade:
- Harvest 100–200 mAh/day, consume 18 mAh/day → 5–10x surplus
- System is solar-sustainable, battery rarely below 80%

**Worst case** — week of heavy overcast, deep winter, partial shade:
- Harvest 30–60 mAh/day, consume 18 mAh/day → still positive but thin margin
- Battery acts as a buffer; at 1100 mAh it can carry ~60 days of pure deep sleep with zero solar
- More realistically: system survives a 2–4 week dark stretch even without any harvest

## Where the math could go wrong (caution flags)

- **Real WiFi connect time** is variable. If your router is far or WiFi is congested, connect can take 10–15s instead of 4s. Multiplies consumption ~2–3x.
- **Panel rated specs are optimistic** — real panels at 25°C in standard test conditions. Outdoor at 40°C in real sun: deliver ~80% of rated.
- **Battery aging**: a 1100mAh LiPo will be ~700–800mAh after 2 years.
- **Self-discharge** of LiPo: ~2–3% per month, negligible vs. cycle losses.
- **TP4056 won't charge in dim light**: panels need to produce >4.4V before charging starts. Mornings/evenings contribute little. CN3791 MPPT would fix this.

## Optimization levers if needed

If real-world testing shows the battery dropping over time:

1. **Increase sleep interval** — 30 min instead of 15 min cuts consumption by ~45%
2. **Disable WiFi reconnect retries** — set strict reboot_timeout
3. **Use ESP-NOW instead of WiFi+MQTT** — 10x less power, but needs a gateway
4. **Swap TP4056 → CN3791 MPPT** — biggest single improvement, 2–3x more harvest
5. **Add a third panel in parallel** — more current, helps in cloudy conditions

## Bottom line

For an outdoor plant monitor with reasonable sun exposure and 15-minute reporting, **the math works comfortably with the TP4056 + your panels**. The thin margin scenario is winter overcast in heavy shade — but even then, the 1100mAh battery covers weeks of deficit.

Build the breadboard. Measure real currents with a USB ammeter. If reality matches the model within 30%, you're solar-viable.
