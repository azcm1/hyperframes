import json,sys
for n in sys.argv[1:]:
    w=[x for s in json.load(open(f"tx/{n}_en.json")) for x in s["w"]]
    print("==",n)
    print(" ".join(f"{a:.1f}:{t.strip()}" for a,b,t in w))
