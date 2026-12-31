"""Is our window fully behind other windows? macOS still calls a covered window visible when the one in front is
see-through or shaped, so WebKit goes on animating it. This works it out from the window list (sizes only)."""
EDGE = 14   # rounded corners and hairline gaps don't count as showing


def left_over(rect, over) -> list:
    """The parts of rect (x, y, w, h) that none of the rects in over hide."""
    parts = [rect]
    for ox, oy, ow, oh in over:
        nxt = []
        for x, y, w, h in parts:
            l, t, r, b = max(x, ox), max(y, oy), min(x + w, ox + ow), min(y + h, oy + oh)
            if l >= r or t >= b:
                nxt.append((x, y, w, h)); continue
            nxt += [p for p in ((x, y, w, t - y), (x, b, w, y + h - b), (x, t, l - x, b - t), (r, t, x + w - r, b - t))
                    if p[2] > 0 and p[3] > 0]
        parts = nxt
        if not parts:
            break
    return parts


def covered(number: int) -> bool:
    import Quartz as Q
    over, me = [], None
    for w in Q.CGWindowListCopyWindowInfo(Q.kCGWindowListOptionOnScreenOnly | Q.kCGWindowListExcludeDesktopElements, 0) or []:  # front to back
        b = w["kCGWindowBounds"]
        r = (b["X"], b["Y"], b["Width"], b["Height"])
        if w["kCGWindowNumber"] == number:
            me = r
            break
        if w["kCGWindowLayer"] == 0 and w.get("kCGWindowAlpha", 1) > 0.98:  # not the Dock, menus or overlays: those are mostly clear
            over.append(r)
    if not me or not over:
        return False
    x, y, w, h = me
    if w <= 2 * EDGE or h <= 2 * EDGE:
        return False
    return not left_over((x + EDGE, y + EDGE, w - 2 * EDGE, h - 2 * EDGE), over)
