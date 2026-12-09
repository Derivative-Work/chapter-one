"""Flow lines from a painting: where the painter's lines run, so brushstrokes can follow them instead of crossing them.

A structure tensor of the image gives, at every pixel, the direction along the nearest edge (along a shelf, down a book
spine, along a stone course). Streamlines traced through that field from a grid of seeds are returned as polylines in
image coordinates (u right, v up, both 0..1); the caller maps them onto its surface and hands them to Brushstroke
Tools as flow curves. Flat areas, where no direction is meaningful, get no line. numpy only (Blender's own).
"""
import numpy as np


def _blur(a, k):
    for ax in (0, 1):
        c = np.cumsum(np.pad(a, [(k + 1, k) if i == ax else (0, 0) for i in range(2)], mode="edge"), axis=ax)
        a = (np.take(c, range(2 * k + 1, c.shape[ax]), axis=ax) - np.take(c, range(0, c.shape[ax] - 2 * k - 1), axis=ax)) / (2 * k + 1)
    return a


def field(rgb, sigma=3):
    """rgb: H x W x 3 floats, row 0 at the top. Returns the unit tangent (tx, ty in pixels, y down) and coherence 0..1."""
    g = rgb[..., :3].mean(-1)
    g = _blur(g, 1)
    gy, gx = np.gradient(g)
    jxx, jyy, jxy = _blur(gx * gx, sigma), _blur(gy * gy, sigma), _blur(gx * gy, sigma)
    theta = 0.5 * np.arctan2(2 * jxy, jxx - jyy) + np.pi / 2  # along the edge
    energy = jxx + jyy
    coh = np.sqrt((jxx - jyy) ** 2 + 4 * jxy ** 2) / (energy + 1e-9)
    strength = np.clip(energy / (np.percentile(energy, 90) + 1e-9), 0, 1) * coh
    return np.cos(theta), np.sin(theta), strength


def streamlines(rgb, spacing=14, step=2.0, steps=28, min_strength=0.08, sigma=3, keep=6):
    """Polylines [(u, v), ...] along the image's edges; each has `keep`+1 points per direction at most."""
    h, w = rgb.shape[:2]
    tx, ty, st = field(rgb, sigma)
    out = []
    for y0 in range(spacing // 2, h, spacing):
        for x0 in range(spacing // 2, w, spacing):
            if st[y0, x0] < min_strength:
                continue
            halves = []
            for sign in (1, -1):
                x, y, px, py, pts = float(x0), float(y0), None, None, []
                for _ in range(steps):
                    xi, yi = int(round(x)), int(round(y))
                    if not (0 <= xi < w and 0 <= yi < h) or st[yi, xi] < min_strength * 0.5:
                        break
                    dx, dy = tx[yi, xi], ty[yi, xi]
                    if px is None:
                        dx, dy = dx * sign, dy * sign
                    elif dx * px + dy * py < 0:
                        dx, dy = -dx, -dy
                    x, y, px, py = x + dx * step, y + dy * step, dx, dy
                    pts.append((x, y))
                halves.append(pts)
            line = halves[1][::-1] + [(float(x0), float(y0))] + halves[0]
            if len(line) < 6:
                continue
            idx = np.linspace(0, len(line) - 1, min(len(line), 2 * keep + 1)).round().astype(int)
            out.append([(line[i][0] / w, 1 - line[i][1] / h) for i in idx])
    return out


def add_to_flow_object(flow_ob, lines_3d):
    """lines_3d: polylines of points in flow_ob's local space. Appends them to its hair-curves data."""
    cu = flow_ob.data
    n0 = len(cu.points)
    cu.add_curves([len(l) for l in lines_3d])
    pos = np.zeros(len(cu.points) * 3, np.float32)
    cu.attributes["position"].data.foreach_get("vector", pos)
    pos = pos.reshape(-1, 3)
    pos[n0:] = np.array([p for l in lines_3d for p in l], np.float32)
    cu.attributes["position"].data.foreach_set("vector", pos.ravel())
    cu.update_tag()
