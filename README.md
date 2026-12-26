# Vibration Spectrum Analyzer

Time-domain sensor readings can hide periodic behaviour. This simulation shows how a signal's dominant frequency and frequency distribution can be recovered from known synthetic waveforms.

[![Tests](https://github.com/Ykpern/vibration-spectrum/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/vibration-spectrum/actions/workflows/tests.yml)

## Windowing makes leakage measurable

The frequency module calculates a discrete spectrum and dominant component. The independent diagnostics generates windowed sinusoidal samples, applies a Hann window and evaluates discrete Fourier bins, returning the peak frequency and power-weighted spectral centroid.

A Hann window reduces edge discontinuities before the discrete transform. Peak frequency identifies a dominant bin, while power-weighted centroid summarizes energy distribution; neither diagnoses mechanical faults.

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

### Source paths

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`frequency_analysis.py`](frequency_analysis.py) | Calculate discrete spectrum | `spectrum`, `dominant` |
| [`spectral_report.py`](spectral_report.py) | Peak-frequency report (scenario orchestration) | `base_run`, `run` |
| [`harmonic_diagnostics.py`](harmonic_diagnostics.py) | Window and analyze harmonic bins | `spectrum`, `analyze` |

## Two known tones in a 32-sample window

The synthetic segments contain 4 Hz and 8 Hz tones at 32 Hz sampling. Both dominant bins follow their known frequencies and the report marks one dominant-frequency change.

`sample_rate` specifies samples per second; segments provide ID, simulated frequency and sample count.

Input from [`examples/scenario.json`](examples/scenario.json):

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

| Measurement | Result | Report field |
| --- | --- | --- |
| Core differences between dominant frequencies | `1` | `dominant_changes` |
| Peak frequencies and spectral centroids | `[{"id": "a", "peak_hz": 4.0, "centroid_hz": 3.9999080076397737}, {"id": "b", "peak_hz": 8.0, "centroid_hz": 8.000002347955181}]` | `engineering_analysis.segments` |

## Reproduce the simulation

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/vibration-spectrum.git
cd vibration-spectrum
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Explore a different input

Change sample count or frequency and examine resolution and the location of the spectral peak.

## Model assumptions and limits

The direct DFT is educational and computationally expensive for large signals. It is not a calibrated industrial vibration diagnosis.

## Algorithm verification

[`test_harmonic_diagnostics.py`](test_harmonic_diagnostics.py) checks the sample invariants, including:

```python
self.assertEqual([x['peak_hz'] for x in report['segments']], [4, 8])
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_frequency_analysis.py
python test_spectral_report.py
python test_server.py
python test_harmonic_diagnostics.py
python test_client.py
python test_batch_runner.py
```

<details>
<summary>Interactive replay — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>
