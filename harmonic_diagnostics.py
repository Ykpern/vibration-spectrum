"""Hann-windowed DFT with peak frequency and spectral centroid."""

from math import sin,cos,pi,sqrt

def spectrum(samples,rate):
    n=len(samples)
    if n<3 or rate<=0: raise ValueError("Invalid signal")
    weighted=[x*(.5-.5*cos(2*pi*i/(n-1))) for i,x in enumerate(samples)]
    bins=[]
    for k in range(1,n//2+1):
        a=sum(x*cos(2*pi*k*i/n) for i,x in enumerate(weighted))
        b=sum(x*sin(2*pi*k*i/n) for i,x in enumerate(weighted))
        bins.append((k*rate/n,a*a+b*b))
    return bins

def analyze(data):
    rows=[]; rate=data["sample_rate"]
    for segment in data["segments"]:
        samples=[sin(2*pi*segment["frequency"]*i/rate) for i in range(segment["count"])]
        bins=spectrum(samples,rate)
        total=sum(p for f,p in bins)
        rows.append({"id":segment["id"],"peak_hz":max(bins,key=lambda x:x[1])[0],
                     "centroid_hz":sum(f*p for f,p in bins)/total if total else 0})
    return {"segments":rows}
