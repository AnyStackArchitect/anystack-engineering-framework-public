# Numeric test patterns

## Known-answer record

For each case capture:

- Case ID
- Inputs and units
- Mode/branch
- Authoritative formula or explicit assumption
- Independent expected intermediate values
- Independent expected final value
- Allowed rounding/tolerance
- Actual output by API/CLI/UI/report
- Result

## Useful test families

### Unit conversions
B/KB/MB/GB/TB/PB; decimal versus binary; seconds/minutes/hours/days; Mbps versus MB/s.

### Percentages
0, 0.01, 1, 99.99, 100; fraction versus whole-percent representation.

### Time windows
Tiny window, ordinary window, long window, retention boundary, immutability extension.

### Compounding
One interval, multiple intervals, no growth, negative/invalid growth rejection.

### Branch parity
Each transport/mode/platform should have an explicit case rather than relying on one representative branch.

### Rounding
Values immediately around a rounding boundary; confirm rounding occurs at the intended stage rather than repeatedly through intermediate calculations.
