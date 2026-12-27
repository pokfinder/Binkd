"""Research-only baseline; not production quotes or frontend parity.
Input JSON array of stored research batches. No network or credentials.
"""
import json
import math
import sys
from collections import defaultdict
from economic_validation import replay, quote

def evaluate(batches):
    series=defaultdict(dict)
    for batch in batches:
        for symbol,t,p,exchange_t in batch["samples"]:
            if symbol in ("SOL/USD","BTC/USD","ETH/USD") and all(map(math.isfinite,(t,p,exchange_t))) and p>0 and 0<=t-exchange_t<=3:
                series[symbol][t]=p
    output={}
    for symbol, points in series.items():
        samples=sorted(points.items())
        if len(samples)<2: continue
        split=samples[0][0]+.7*(samples[-1][0]-samples[0][0])
        step=samples[0][1]*{"SOL/USD":.00012,"BTC/USD":.00004875,"ETH/USD":.0000825}[symbol]
        bins=defaultdict(lambda:[0,0,0,0,0,0])
        # Non-overlapping five-second windows, asset-specific grid; session anchor approximated by first sample.
        i=0
        while i<len(samples)-1:
            t,p=samples[i]
            start=(math.floor((t+1)/5)+1)*5
            end=start+5
            j=i+1
            while j<len(samples) and samples[j][0]<end: j+=1
            if j==len(samples): break
            if t<split<end:
                i=j
                continue
            offset=0 if end<=split else 3
            for bp in range(-6,7):
                row=math.floor(p/step)+bp
                result=replay(samples[i:j+1],[(start,end,row*step,(row+1)*step)])[0]
                bins[bp][offset+{"hit":0,"miss":1,"void":2}[result]]+=1
            i=j
        output[symbol]={}
        for bp,(h,m,v,hh,mm,vv) in bins.items():
            n=h+m
            # Hoeffding bound assumes independent trials; serial dependence not established.
            upper=min(1,h/n+math.sqrt(math.log(20)/(2*n))) if n else None
            output[symbol][bp]={"train":[h,m,v],"holdout":[hh,mm,vv],"illustrative_upper":upper,"illustrative_multiplier":quote(upper) if upper is not None and n>=1000 and hh+mm>=300 else None,"release_eligible":False}
    return output

if __name__=="__main__":
    with open(sys.argv[1]) as f: batches=json.load(f)
    print(json.dumps(evaluate(batches),indent=2))
