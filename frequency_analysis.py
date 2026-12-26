import math, cmath

def spectrum(samples, rate):
    n = len(samples)
    if not n or rate <= 0:
        raise ValueError('Invalid samples')
    return [(k * rate / n, abs(sum((x * cmath.exp(-2j * math.pi * k * i / n) for i, x in enumerate(samples)))) / n) for k in range(n // 2 + 1)]

def dominant(samples, rate):
    return max(spectrum(samples, rate)[1:], key=lambda p: p[1])[0]
if __name__ == '__main__':
    print(dominant([math.sin(2 * math.pi * 8 * i / 64) for i in range(64)], 64))
