"""Synthesize or ingest multiple numerical vibration segments, compute ranked spectral peaks and RMS amplitudes, and identify changes in the dominant frequency."""
import math
from frequency_analysis import spectrum, dominant

def base_run(data):
    rate = data['sample_rate']
    reports = []
    for s in data['segments']:
        samples = s.get('samples')
        if samples is None:
            samples = [s.get('amplitude', 1) * math.sin(2 * math.pi * s['frequency'] * i / rate) for i in range(s.get('count', rate))]
        if len(samples) < 2:
            raise ValueError('Need at least two samples')
        bins = spectrum(samples, rate)[1:]
        peaks = sorted(bins, key=lambda x: -x[1])[:3]
        reports.append({'id': s['id'], 'dominant_hz': dominant(samples, rate), 'rms': round(math.sqrt(sum((x * x for x in samples)) / len(samples)), 4), 'peaks': [{'hz': f, 'magnitude': round(m, 5)} for f, m in peaks]})
    return {'segments': reports, 'dominant_changes': sum((a['dominant_hz'] != b['dominant_hz'] for a, b in zip(reports, reports[1:])))}


from harmonic_diagnostics import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
