# Vibration Spectrum Analyzer

Estimate dominant frequency from synthetic sampled vibration signals.

## Overview

- Discrete Fourier transform
- Magnitude spectrum
- Dominant frequency identification

## Architecture

The DFT evaluates frequency bins directly, keeping the implementation readable and dependency-free.

The project is an independent, locally runnable engineering prototype. Its core logic is deliberately separated from the command-line demonstration to make it reusable from other Python code.

## Getting started

Requires Python 3.10+; uses the Python standard library unless otherwise noted. From the repository root:

```sh
python app.py
```

## Project layout

| File | Responsibility |
|---|---|
| `app.py` | Implementation and runnable demonstration |
| `test_app.py` | Deterministic behavior and edge-case checks |
| `README.md` | Documentation and usage |
| `.github/workflows/tests.yml` | Automated validation |

## Tests

```sh
python test_app.py
```

The tests check expected behavior against known inputs and do not require access to external services.

## Engineering considerations

Quadratic-time demonstration suitable for small signals; no machine condition diagnosis.

## Extensions

Potential next steps include larger datasets, stronger validation, observability and integration tests appropriate for a production deployment.
