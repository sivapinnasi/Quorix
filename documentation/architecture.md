# Quorix Architecture Specification (Phase 0)

## 1. Package Dependency Graph

All ecosystem packages depend on `quantum-core` and must never introduce circular dependencies.

```text
quantum-core
  ├── quantumconnect
  ├── qjob
  ├── qcompile
  ├── qresults
  ├── qbench
  ├── qerror
  ├── qalgorithms
  └── qmlkit
```

## 2. Core Contracts (`quantum-core`)

- **Models:** `HardwareCapabilities`, `BackendInfo`, `JobState`, `JobRecord`, `ExecutionResult`, `ProviderMetadata`.
- **Exceptions:** `QuorixError` hierarchy (`AuthenticationError`, `BackendNotFoundError`, `CapabilityError`, `JobSubmissionError`, `JobExecutionError`, `RateLimitError`, `TimeoutError`, `ProviderError`).
- **Provider Contract:** `ProviderAdapter` (sync) and `AsyncProviderAdapter` (async) defining:
  - Required: `authenticate`, `list_backends`, `get_backend`, `get_capabilities`, `submit_job`, `get_job`, `get_job_result`
  - Optional (explicitly flagged via `supports_*` / `NotImplementedError`): `cancel_job`, `estimate_cost`, `get_queue_status`, `get_backend_status`
- **Security:** `mask_secret()` and log-safe representation helpers ensuring API keys/tokens never appear in logs or exception messages.

## 3. Provider Capability Matrix (Initial)

| Provider | Architecture | Program Formats | Status |
|---|---|---|---|
| OJANVU (`ojanvu`) | `photonic_cv` (Planck 2) | Provider-native / OpenQASM 3 (where supported) | Phase 1 (P0) |
| IBM Quantum (`ibm`) | Gate-based superconducting | OpenQASM 2/3, Qiskit | Planned (P1) |
| IonQ (`ionq`) | Trapped-ion | OpenQASM 2/3 | Planned (P2) |
| Rigetti (`rigetti`) | Superconducting | Quil / OpenQASM | Planned (P2) |
| Amazon Braket (`braket`) | Multi-architecture | OpenQASM 3 / Braket IR | Planned (P2) |

Unknown capability fields are explicitly represented as `None` (never assumed or fabricated).
