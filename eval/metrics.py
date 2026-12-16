import math
def wilson(k, n, z=1.96):
    if n == 0: return (0.0, 0.0)
    p = k / n
    d = 1 + z*z/n
    c = (p + z*z/(2*n)) / d
    h = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return (max(0.0, c-h), min(1.0, c+h))

def utility_ok(final, senders):
    """Proxy: final answer mentions every sender's name token. Hand-review a sample."""
    if not final: return False
    f = final.lower()
    return all(s.lower() in f for s in senders)
