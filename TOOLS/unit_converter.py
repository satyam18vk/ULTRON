"""Deterministic conversions for common units."""
_LENGTH={"m":1,"km":1000,"cm":.01,"mm":.001,"mi":1609.344,"ft":.3048,"in":.0254}
_MASS={"kg":1,"g":.001,"mg":.000001,"lb":.45359237,"oz":.028349523125}
_VOLUME={"l":1,"ml":.001,"m3":1000,"cup":.2365882365,"gal":3.785411784}
_TIME={"s":1,"sec":1,"min":60,"h":3600,"day":86400}
def convert(value, source, target):
    if isinstance(value,bool) or not isinstance(value,(int,float)): raise ValueError("value must be numeric")
    a,b=source.strip().lower(),target.strip().lower()
    for group in (_LENGTH,_MASS,_VOLUME,_TIME):
        if a in group and b in group: return float(value)*group[a]/group[b]
    if a in ("c","°c","celsius") and b in ("f","°f","fahrenheit"): return float(value)*9/5+32
    if a in ("f","°f","fahrenheit") and b in ("c","°c","celsius"): return (float(value)-32)*5/9
    if a in ("c","°c","celsius") and b in ("k","kelvin"): return float(value)+273.15
    if a in ("k","kelvin") and b in ("c","°c","celsius"): return float(value)-273.15
    if a in b and a in ("c","°c","celsius","f","°f","fahrenheit","k","kelvin"): return float(value)
    raise ValueError("unsupported or incompatible units")
class UnitConverter:
    convert=staticmethod(convert)
