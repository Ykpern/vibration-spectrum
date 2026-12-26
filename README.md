# Vibration Spectrum Analyzer

[![Tests](https://github.com/Ykpern/vibration-spectrum/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/vibration-spectrum/actions/workflows/tests.yml)

Time-domain sensor readings can hide periodic behaviour. This simulation shows how a signal's dominant frequency and frequency distribution can be recovered from known synthetic waveforms.

## How it works

The frequency module calculates a discrete spectrum and dominant component. The independent diagnostics generates windowed sinusoidal samples, applies a Hann window and evaluates discrete Fourier bins, returning the peak frequency and power-weighted spectral centroid.

### Windowed frequency spectrum

The diagnostics generate a synthetic sinusoid, apply a Hann window and evaluate discrete Fourier bins for peak frequency and spectral centroid.

```mermaid
flowchart LR
    A["Segment frequency, sample count and rate"] --> B["Generate sinusoid samples"]
    B --> C{"Sample count and rate valid?"}
    C -->|No| X["Reject invalid signal"]
    C -->|Yes| D["Apply Hann window"]
    D --> E["For each frequency bin compute cosine projection"]
    D --> F["For each frequency bin compute sine projection"]
    E --> G["Calculate spectral power"]
    F --> G
    G --> H["Select maximum-power frequency"]
    G --> I["Compute power-weighted centroid"]
    H --> J["Segment spectral diagnostics"]
    I --> J
```

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/vibration-spectrum.git
cd vibration-spectrum
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`sample_rate` specifies samples per second; segments provide ID, simulated frequency and sample count.

| Field | Shape in the fixture |
| --- | --- |
| `sample_rate` | integer |
| `segments` | array (2 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "sample_rate": 32,
  "segments": [
    {
      "id": "a",
      "frequency": 4,
      "count": 32
    },
    {
      "id": "b",
      "frequency": 8,
      "count": 32
    }
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `dominant_changes` | Core differences between dominant frequencies | `1` |
| `engineering_analysis.segments` | Peak frequencies and spectral centroids | `[{"id": "a", "peak_hz": 4.0, "centroid_hz": 3.9999080076397737}, {"id": "b", "peak_hz": 8.0, "centroid_hz": 8.000002347955181}]` |

The `engineering_analysis` section comes from `harmonic_diagnostics.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Change sample count or frequency and examine resolution and the location of the spectral peak.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`frequency_analysis.py`](frequency_analysis.py) | Calculate discrete spectrum. |
| [`spectral_report.py`](spectral_report.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`harmonic_diagnostics.py`](harmonic_diagnostics.py) | Window and analyze harmonic bins. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `harmonic_diagnostics.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_harmonic_diagnostics.py`](test_harmonic_diagnostics.py) pins the following sample expectations (excerpt):

```python
self.assertEqual([x['peak_hz'] for x in report['segments']], [4, 8])
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_frequency_analysis.py
python test_spectral_report.py
python test_server.py
python test_harmonic_diagnostics.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

The direct DFT is educational and computationally expensive for large signals. It is not a calibrated industrial vibration diagnosis.
