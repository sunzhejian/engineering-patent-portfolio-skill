# Evidence and Claim Policy

## Truth Labels

| Status | Meaning | May support an independent claim? |
|---|---|---|
| `implemented` | Present in inspectable source, hardware drawing, or configuration | Yes, when the evidence proves the limitation |
| `tested` | Reproduced by a test, log, dataset, or controlled experiment | Yes |
| `simulation` | Produced by a declared numerical or physical simulation | Only for a simulated method or embodiment; never as a field result |
| `planned` | Intended but not implemented | No |
| `unknown` | Not verified | No |

## Evidence Strength

Prefer multiple independent forms of evidence:

1. source or engineering drawing proves implementation;
2. test or log proves behavior;
3. dataset proves quantitative input/output;
4. field photo proves physical existence, not internal function;
5. simulation input and solver configuration prove reproducibility of a simulation, not a field deployment.

## Claim Mapping

Map each claim limitation to evidence, not only each whole claim. A single evidence ID may support multiple limitations, but record the specific file, function, figure, test name, log event, or dataset column.

Block a claim when:

- the only support is a planned roadmap;
- the only support is a UI label or marketing sentence;
- the measurement has no units, calibration, timestamp, source, or raw record;
- an acknowledgement is described as a stronger feedback signal than it actually is;
- a generated illustration is presented as a photographed prototype;
- a synthetic dataset is presented as measured data.

## Quantitative Statements

For each number, retain the source file and SHA-256, units, coordinate/time basis, sample size, exclusion rules, computation script, version, uncertainty or error metric, and distinction between specification, simulation, bench test, and field measurement.

## Secret Handling

Exclude credentials, session secrets, access tokens, private keys, Wi-Fi passwords, personal accounts, private hostnames, and unnecessary internal paths. Replace them with descriptive placeholders before generating any public artifact.
