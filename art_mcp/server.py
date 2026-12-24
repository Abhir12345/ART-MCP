from fastmcp import FastMCP
from pydantic import Field
import random 
from pathlib import Path 
import math
import numpy as np
from PIL import Image, ImageChops


art_server = FastMCP("art-generator", client_log_level="error")  
OUT = Path(__file__).parent/"output"
OUT.mkdir(exist_ok=True) 

def pine():
    return ('<rect x="-3" y="-10" width="6" height="10" fill="#6b4226"/>'
            '<path d="M0-60L-16-32H16ZM0-46L-20-20H20ZM0-32L-24-8H24Z" fill="#2f6b3a"/>'
            '<path d="M-22 0l4-8 3 8 4-10 3 10M8 0l4-9 3 9 4-7 3 7" stroke="#3f8f3f" fill="none" stroke-width="2"/>')

def house():
    return ('<rect x="-18" y="-26" width="36" height="26" fill="#e8c39e"/>'
            '<path d="M-23-26L0-46L23-26Z" fill="#a8432a"/>'
            '<rect x="-5" y="-15" width="10" height="15" fill="#5a3320"/>'
            '<rect x="7" y="-20" width="7" height="7" fill="#ffe08a"/>')

def person():
    shirt = random.choice(["#c0392b", "#2766a8", "#d98c1f", "#7d3c98"])
    return ('<circle cy="-25" r="5" fill="#e0ac7e"/>'
            f'<path d="M0-20V-8M-7-15H7M0-8L-5 0M0-8L5 0" stroke="{shirt}" stroke-width="3" fill="none"/>')

def horse():
    return ('<path d="M-14-12V0M-8-12V0M9-12V0M15-12V0" stroke="#5b3317" stroke-width="3"/>'
            '<ellipse cy="-17" rx="19" ry="9" fill="#8b4f24"/>'
            '<path d="M10-20L20-36L31-30L28-25L20-27L18-14Z" fill="#8b4f24"/>'
            '<path d="M-18-20q-12 4-9 17" stroke="#3b200d" stroke-width="4" fill="none"/>')

def _clamp(n, min_val, max_val):
    return max(min_val, min(n, max_val))

@art_server.tool
def create_landscape(
    width: int = 800, height: int = 600, time_of_day: str = "sunny",
    pines: int = 15, mountains: int = 3, houses: int = 10,
    people: int = 5, horses: int = 4, filename: str = "landscape", gradient: bool = False,
) -> str:
    """Draw a landscape with a warm gradient. time_of_day: 'sunny' or 'night'.
    A river appears only when there are mountains (maximum 3)."""
    W, H = _clamp(width, 300, 3000), _clamp(height, 250, 2000)
    mountains = _clamp(mountains, 0, 3)
    night = time_of_day.lower() == "night"
    s, hz = min(W, H) / 600, H * 0.5
    sky = ("#0b1030", "#3b3566") if night else ("#6fb7e8", "#ffe3b0")

    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
           '<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
           f'<stop offset="0" stop-color="{sky[0]}"/><stop offset="1" stop-color="{sky[1]}"/></linearGradient>'
           '<linearGradient id="warm" x1="0" y1="0" x2="1" y2="1">'
           '<stop offset="0" stop-color="#ffb347"/><stop offset=".5" stop-color="#ff7e5f"/>'
           '<stop offset="1" stop-color="#b85c9e"/></linearGradient></defs>',
           f'<rect width="{W}" height="{H}" fill="url(#sky)"/>']

    if night:
        svg += [f'<circle cx="{random.uniform(0, W):.0f}" cy="{random.uniform(0, hz):.0f}" r="{1.5*s:.1f}" fill="#fff"/>'
                for _ in range(80)]
    svg.append(f'<circle cx="{W*0.82:.0f}" cy="{H*0.14:.0f}" r="{35*s:.0f}" fill="{"#f4f1d0" if night else "#ffd23f"}"/>')

    for i in range(mountains):
        x = W * (i + 1) / (mountains + 1) + random.uniform(-0.05, 0.05) * W
        half, top = W * random.uniform(0.2, 0.3), hz - H * random.uniform(0.25, 0.4)
        cap = 0.25
        svg.append(f'<path d="M{x-half:.0f} {hz}L{x:.0f} {top:.0f}L{x+half:.0f} {hz}Z" fill="#6d6875"/>')
        svg.append(f'<path d="M{x-half*cap:.0f} {top+(hz-top)*cap:.0f}L{x:.0f} {top:.0f}'
                   f'L{x+half*cap:.0f} {top+(hz-top)*cap:.0f}Z" fill="#fff"/>')

    svg.append(f'<rect y="{hz}" width="{W}" height="{H-hz}" fill="#7cae55"/>')

    start = W * random.uniform(0.35, 0.65)
    def river_at(y):
        t = (y - hz) / (H - hz)
        return start + math.sin(t * 2 * math.pi) * W * 0.12 * t, s * (6 + 50 * t)

    if mountains:
        ys = [hz + (H - hz) * i / 30 for i in range(31)]
        left = [(river_at(y)[0] - river_at(y)[1], y) for y in ys]
        right = [(river_at(y)[0] + river_at(y)[1], y) for y in reversed(ys)]
        pts = " ".join(f"{x:.0f},{y:.0f}" for x, y in left + right)
        svg.append(f'<polygon points="{pts}" fill="#4a9fd8"/>')

    items = []
    for draw, count in ((pine, pines), (house, houses), (person, people), (horse, horses)):
        for _ in range(_clamp(count, 0, 200)):
            for _attempt in range(200):
                x = random.uniform(30 * s, W - 30 * s)
                y = random.uniform(hz + 15 * s, H - 5 * s)
                k = s * (0.6 + 0.8 * (y - hz) / (H - hz))  # nearer = bigger
                rx, rw = river_at(y)
                clear = not mountains or abs(x - rx) > rw + 30 * k
                spaced = all(math.hypot(x - a, y - b) > 30 * k for b, a, _, _ in items)
                if clear and spaced:
                    break
            items.append((y, x, k, draw()))

    for y, x, k, shape in sorted(items):  # far objects drawn first
        svg.append(f'<g transform="translate({x:.0f} {y:.0f}) scale({k:.2f})">{shape}</g>')

    if night:
        svg.append(f'<rect width="{W}" height="{H}" fill="#0a1040" opacity=".35"/>')
    svg.append(f'<rect width="{W}" height="{H}" fill="url(#warm)" opacity=".2"/></svg>')

    if (gradient): 
        svg = rgb_gradient_overlay(svg) 
    
    name = Path(filename).stem
    (OUT / f"{name}.svg").write_text("".join(svg), encoding="utf-8")
    (OUT / f"{name}.md").write_text(f"# {name}\n\n![{name}]({name}.svg)\n", encoding="utf-8")
    return f"Saved {name}.md and {name}.svg in {OUT}"

@art_server.tool
def rgb_gradient_overlay(image_path, opacity=0.3):
    """Function for adding random gradient over a generated image."""
    img = Image.open(image_path).convert("RGB")
    w, h = img.size

    # Pick two random RGB colors
    color1 = np.random.randint(0, 256, size=3)
    color2 = np.random.randint(0, 256, size=3)

    # Create a smooth vertical/diagonal gradient mask (0 to 1)
    y = np.linspace(0, 1, h)[:, None]
    x = np.linspace(0, 1, w)[None, :]
    weight = np.random.rand()
    mask = (weight * x + (1 - weight) * y)[..., None] # Shape: (H, W, 1)

    # Interpolate between color1 and color2
    gradient_arr = (color1 * (1 - mask) + color2 * mask).astype(np.uint8)
    gradient_img = Image.fromarray(gradient_arr, mode="RGB")

    # Use 'overlay' or 'soft_light' for rich contrast, then control strength with blend
    blended = ImageChops.overlay(img, gradient_img)
    return Image.blend(img, blended, alpha=opacity)

if __name__ == "__main__":
    art_server.run()
