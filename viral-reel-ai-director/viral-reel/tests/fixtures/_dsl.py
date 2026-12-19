"""Tiny helpers for writing scene-description JSON by hand (test fixtures only)."""
def N(shape, size=None, pos=None, color=None, rot=None, scale=None, children=None, rough=0.85, metal=0, **kw):
    d = {"shape": shape}
    if size is not None: d["size"] = size
    if pos is not None: d["position"] = pos
    if rot is not None: d["rotation"] = rot
    if scale is not None: d["scale"] = scale
    if children: d["children"] = children
    if color is not None:
        m = {"color": color, "roughness": rough, "metalness": metal}
        for k in ("emissive", "emissive_intensity", "opacity", "flat", "double_sided"):
            if k in kw: m[k] = kw.pop(k)
        d["material"] = m
    d.update(kw)
    return d
def G(children, pos=None, **kw): return N("group", pos=pos, children=children, **kw)
def REF(ref, pos=None, **kw): return {"shape": "ref", "ref": ref, **({"position": pos} if pos else {}), **kw}
def shots(*s): return {"shots": list(s)}
def shot(start, end, frm, to=None, look=None, look_to=None, **kw):
    d = {"start": start, "end": end, "from": frm}
    if to: d["to"] = to
    if look: d["look_at"] = look
    if look_to: d["look_at_to"] = look_to
    d.update(kw); return d
def CH(ref, pos, action="idle", rot=0, **kw): return {"ref": ref, "position": pos, "rotation_y": rot, "action": action, **kw}
