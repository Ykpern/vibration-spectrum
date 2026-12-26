from frequency_analysis import dominant
import math
assert dominant([math.sin(2 * math.pi * 5 * i / 32) for i in range(32)], 32) == 5
print('Spectrum test passed')
