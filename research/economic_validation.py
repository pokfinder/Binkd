"""Offline economic validation. No live wagering or production pricing."""
import math
import unittest

def quote(probability_upper, target=0.97):
    """Conservative total-return quote; None means unavailable.
    probability_upper must be an independently validated upper bound.
    Round down to cents of multiplier, never up.
    """
    if not math.isfinite(probability_upper) or not 0 < probability_upper <= 1:
        return None
    if not math.isfinite(target) or not 0 < target < 1:
        return None
    cents = math.floor(100 * target / probability_upper)
    while cents > 100 and probability_upper * (cents / 100) > target:
        cents -= 1
    return cents / 100 if cents > 100 else None

def replay(samples, targets, max_gap=3):
    """Replay monotone interpolated midpoint segments.
    samples: ordered (seconds, price); targets: (start,end,low,high).
    Return hit/miss/void. Missing coverage voids unresolved targets.
    """
    if any(not math.isfinite(t) or not math.isfinite(p) or p <= 0 for t,p in samples):
        raise ValueError("invalid samples")
    if any(b[0]<=a[0] for a,b in zip(samples,samples[1:])):
        raise ValueError("unordered samples")
    def price(a,b,t):
        u=(t-a[0])/(b[0]-a[0])
        return a[1]+(b[1]-a[1])*u*u*(3-2*u)
    results=[]
    for start,end,low,high in targets:
        if not all(map(math.isfinite,(start,end,low,high))) or start>=end or low>high:
            raise ValueError("invalid target")
        outcome="void"
        if samples and samples[0][0]<=start:
            for a,b in zip(samples,samples[1:]):
                l,h=max(start,a[0]),min(end,b[0])
                if h<=l: continue
                if b[0]-a[0]>max_gap: break
                x,y=price(a,b,l),price(a,b,h)
                hit=max(x,y)>=low and min(x,y)<=high
                if h==end and ((x<low and y<=low) or (x>high and y>=high)):
                    hit=False
                if hit:
                    outcome="hit"; break
                if h>=end:
                    outcome="miss"; break
        results.append(outcome)
    return results

class Tests(unittest.TestCase):
    def test_quotes(self):
        for i in range(1,10001):
            p=i/10000
            m=quote(p)
            if m is not None:
                self.assertGreater(m,1)
                self.assertLessEqual(p*m,.97)
        self.assertIsNone(quote(1))
        self.assertIsNone(quote(float("nan")))
        self.assertEqual(quote(.5),1.94)
    def test_replay(self):
        self.assertEqual(replay([(0,100),(1,102),(2,100)],[(0,2,101,102),(0,2,103,104),(0,3,103,104)]),["hit","miss","void"])
        self.assertEqual(replay([(0,100),(5,110)],[(0,5,101,102)]),["void"])
        self.assertEqual(replay([(0,100),(1,101)],[(0,1,101,102)]),["miss"])

if __name__=="__main__":
    unittest.main()
