<div align="center">

# ⚛️ Quorix

### **A Modular, Hardware-Agnostic Python Ecosystem for Real Quantum Computing**

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-7C3AED?style=for-the-badge&logo=apache&logoColor=white)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-0EA5E9?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![PyPI](https://img.shields.io/badge/PyPI-quorix-10B981?style=for-the-badge&logo=pypi&logoColor=white)](https://pypi.org/project/quorix/)
[![CI](https://img.shields.io/badge/CI-GitHub_Actions-2563EB?style=for-the-badge&logo=githubactions&logoColor=white)](.github/workflows/ci.yml)
[![Code Style: Ruff](https://img.shields.io/badge/Style-Ruff-F59E0B?style=for-the-badge&logo=ruff&logoColor=white)](pyproject.toml)
[![Type Checked: mypy](https://img.shields.io/badge/Typing-mypy_strict-EC4899?style=for-the-badge)](pyproject.toml)

<br/>

*Develop, compile, execute, benchmark, analyze, and reproduce quantum experiments on real quantum hardware through one unified Python SDK.*

[Quick Start](#-quick-start) • [Ecosystem Cards](#-ecosystem-packages) • [Architecture](#-architecture) • [Providers](#-supported-providers) • [Contributing](#-contributing) • [License](#-license)

</div>

---

> [!IMPORTANT]
> **Hardware-First Philosophy:** Quorix prioritizes real quantum hardware execution over simulation. Unknown hardware capabilities remain explicitly `None` rather than being guessed or fabricated, and raw provider responses are always preserved.

---

## ✨ Why Quorix?

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>🔌 Provider-Agnostic Connectivity</h3>
      Connect to photonic, superconducting, and trapped-ion QPUs through a unified sync &amp; async interface without losing hardware-native capabilities.
    </td>
    <td width="50%" valign="top">
      <h3>🛡️ Security &amp; Type Safety First</h3>
      Strict <code>mypy</code> typing, Pydantic v2 validation, and automatic secret masking ensure API keys never leak into logs or exception messages.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🧪 Scientific Reproducibility</h3>
      Every execution preserves raw provider responses, normalized job states, and explicit capability descriptors—never manufacturing missing probabilities.
    </td>
    <td width="50%" valign="top">
      <h3>🧩 Modular Monorepo Design</h3>
      Install only what you need (e.g. <code>quantumconnect</code>) or install the full <code>quorix</code> meta-package with zero circular dependencies.
    </td>
  </tr>
</table>

---

## 📦 Ecosystem Packages

<table>
  <tr>
    <td width="33%" valign="top">
      <h4>🧱 <code>quantum-core</code></h4>
      <img src="https://img.shields.io/badge/Status-Active-10B981?style=flat-square" alt="Active"/>
      <br/><br/>
      Shared Pydantic models, <code>QuorixError</code> hierarchy, secret masking, and sync/async provider contracts.
    </td>
    <td width="33%" valign="top">
      <h4>🔗 <code>quantumconnect</code></h4>
      <img src="https://img.shields.io/badge/Status-Active-10B981?style=flat-square" alt="Active"/>
      <br/><br/>
      Provider registration, credential resolution, HTTPX connection management, and hardware discovery.
    </td>
    <td width="33%" valign="top">
      <h4>⚙️ <code>qjob</code></h4>
      <img src="https://img.shields.io/badge/Status-Phase_2-6366F1?style=flat-square" alt="Phase 2"/>
      <br/><br/>
      Quantum job submission, normalized lifecycle tracking, async monitoring, and optional persistence.
    </td>
  </tr>
  <tr>
    <td width="33%" valign="top">
      <h4>🛠️ <code>qcompile</code></h4>
      <img src="https://img.shields.io/badge/Status-Phase_3-6366F1?style=flat-square" alt="Phase 3"/>
      <br/><br/>
      Hardware-aware circuit compilation, OpenQASM 2/3 &amp; Qiskit translation, and semantic validation.
    </td>
    <td width="33%" valign="top">
      <h4>📊 <code>qbench</code></h4>
      <img src="https://img.shields.io/badge/Status-Phase_4-6366F1?style=flat-square" alt="Phase 4"/>
      <br/><br/>
      Reproducible hardware benchmarking with statistical confidence intervals and provenance metadata.
    </td>
    <td width="33%" valign="top">
      <h4>🩺 <code>qerror</code></h4>
      <img src="https://img.shields.io/badge/Status-Phase_5-6366F1?style=flat-square" alt="Phase 5"/>
      <br/><br/>
      Architecture-aware noise characterization, readout calibration, and error mitigation.
    </td>
  </tr>
  <tr>
    <td width="33%" valign="top">
      <h4>📈 <code>qresults</code></h4>
      <img src="https://img.shields.io/badge/Status-Phase_5-6366F1?style=flat-square" alt="Phase 5"/>
      <br/><br/>
      Result normalization, visualization, experiment manifests, and JSON/CSV/HTML/PDF export.
    </td>
    <td width="33%" valign="top">
      <h4>🧮 <code>qalgorithms</code></h4>
      <img src="https://img.shields.io/badge/Status-Phase_6-6366F1?style=flat-square" alt="Phase 6"/>
      <br/><br/>
      Reusable quantum algorithms (Grover, QAOA, VQE, QFT, QPE) with backend capability checks.
    </td>
    <td width="33%" valign="top">
      <h4>🤖 <code>qmlkit</code></h4>
      <img src="https://img.shields.io/badge/Status-Phase_7-6366F1?style=flat-square" alt="Phase 7"/>
      <br/><br/>
      Hybrid quantum-classical ML workflows, quantum kernels, and PyTorch / JAX integrations.
    </td>
  </tr>
</table>

---

## 🏗️ Architecture

```mermaid
flowchart TD
    APP["Applications & Research Workflows"] --> QC["quantumconnect"]
    APP --> QJ["qjob"]
    APP --> QCP["qcompile"]
    APP --> QB["qbench / qerror / qresults"]
    APP --> QA["qalgorithms / qmlkit"]

    QC --> CORE["quantum-core (Models, Contracts, Security)"]
    QJ --> CORE
    QCP --> CORE
    QB --> CORE
    QA --> CORE

    CORE --> OJANVU["OJANVU (photonic_cv)"]
    CORE --> IBM["IBM Quantum (superconducting)"]
    CORE --> IONQ["IonQ (trapped_ion)"]
    CORE --> RIGETTI["Rigetti QCS (superconducting)"]
    CORE --> BRAKET["Amazon Braket (multi_arch)"]
```

---

## 🚀 Quick Start

### Installation

```bash
# Install the Quorix ecosystem meta-package
pip install quorix

# Or install individual packages
pip install quantum-core quantumconnect
```

<details>
<summary><b>⚡ Synchronous Hardware Discovery &amp; Execution Example (Click to expand)</b></summary>

```python
import providers.ojanvu  # Registers the OJANVU provider adapter
from quantum_core import JobSubmission
from quantumconnect import QuantumClient

# Reads QUORIX_OJANVU_API_KEY from environment or pass api_key="..."
client = QuantumClient(provider="ojanvu", api_key="YOUR_API_KEY")

for backend in client.backends():
    print(backend.backend_id, backend.architecture, backend.capabilities)

job = client.submit_job(
    JobSubmission(
        program="OPENQASM 3.0;",
        program_format="openqasm3",
        backend_id="planck-2",
        shots=1000,
    )
)
result = client.get_job_result(job.job_id)
print(result.counts)
```

</details>

<details>
<summary><b>🔄 Asynchronous Client Example (Click to expand)</b></summary>

```python
import asyncio
import providers.ojanvu  # Registers the OJANVU provider adapter
from quantumconnect import AsyncQuantumClient


async def main() -> None:
    async with AsyncQuantumClient(provider="ojanvu", api_key="YOUR_API_KEY") as client:
        backends = await client.backends()
        print([b.name for b in backends])


asyncio.run(main())
```

</details>

---

## 🌐 Supported Providers

| Provider | Architecture | Status | Badge |
|---|---|---|---|
| **OJANVU** | `photonic_cv` (Planck 2) | Adapter & Mocked Suite Ready | ![P0](https://img.shields.io/badge/Priority-P0_Active-10B981?style=flat-square) |
| **IBM Quantum** | Gate-based Superconducting | Adapter & Mocked Suite Ready | ![P1](https://img.shields.io/badge/Priority-P1_Active-10B981?style=flat-square) |
| **Custom QPU** | Any (`ProviderAdapter`) | Public Contract Ready | ![P1](https://img.shields.io/badge/Priority-P1_Ready-0EA5E9?style=flat-square) |
| **IonQ** | Trapped-Ion | Adapter & Mocked Suite Ready | ![P2](https://img.shields.io/badge/Priority-P2_Active-10B981?style=flat-square) |
| **Rigetti QCS** | Gate-based Superconducting | Adapter & Mocked Suite Ready | ![P2](https://img.shields.io/badge/Priority-P2_Active-10B981?style=flat-square) |
| **Amazon Braket** | Multi-Architecture | Adapter & Mocked Suite Ready | ![P2](https://img.shields.io/badge/Priority-P2_Active-10B981?style=flat-square) |

---

## 🧪 Local Development

> [!TIP]
> Quorix uses `uv` for fast workspace management, `ruff` for linting/formatting, `mypy` for strict type checking, and `pytest` for testing.

```bash
# Sync workspace dependencies
uv sync --all-extras

# Run linter, strict type checker, and test suite
uv run ruff check .
uv run mypy
uv run pytest -v --cov
```

---

## 🤝 Contributing

Contributions are welcome! Every pull request must pass:
- `ruff check .` (linting & formatting)
- `mypy` (strict type checking)
- `pytest` (unit & deterministic integration tests)

See [documentation/architecture.md](documentation/architecture.md) and [prd.md](prd.md) for architectural guidelines and the phase-wise roadmap.

---

## 👨‍💻 Author & Credits

<table>
  <tr>
    <td>
      <strong>Sivakumar Pinnasi</strong> (<code>@sivapinnasi</code>)<br/>
      Creator &amp; Lead Maintainer of Quorix<br/>
      📧 <a href="mailto:sivakumar.pinnasi@cryptopix.in">sivakumar.pinnasi@cryptopix.in</a> •
      🐙 <a href="https://github.com/sivapinnasi">github.com/sivapinnasi</a>
    </td>
  </tr>
</table>

---

## 📄 License

This project is open-source software licensed under the **Apache License 2.0** — see the [LICENSE](LICENSE) file for full details.
Copyright © 2026 Sivakumar Pinnasi.
