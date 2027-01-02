"""SQ-ATOMICA-EXP002: ideal standing wave spacing; not atomic simulation."""
import json
import math
def spacing(f_hz, c=1500.0):
    if f_hz <= 0 or c <= 0:
        raise ValueError("positive parameters required")
    return c/(2*f_hz)
def run():
    rows=[{"MHz":f,"spacing_um":spacing(f*1e6)*1e6} for f in (1,5,10,100)]
    assert math.isclose(rows[1]["spacing_um"],150)
    assert math.isclose(spacing(2e6),spacing(1e6)/2)
    return {"experiment":"SQ-ATOMICA-EXP002","model":"ideal continuum water","rows":rows,"checks":2,"limits":"No force, attenuation, cavitation or atomic resolution modeled."}
if __name__=="__main__":
    print(json.dumps(run(),indent=2))
