"""Scene timing shared by narration, captions and sound effects.
MUST match remotion/src/compositions/EpisodeVideo.tsx (TRANSITION_FRAMES, transitionFor)."""
FPS = 30
TRANSITION_FRAMES = 12
VERDICT_LAND_S = 1.2  # the verdict stamp slams down this long after its scene starts (scenes/Verdict.tsx)


def transition_for(scene: dict, i: int) -> str:
    if i == 0:
        return "none"
    if scene.get("transition"):
        return scene["transition"]
    t = scene["type"]
    if t == "chapter":
        return "wipe"
    if t == "teaser":
        return "flip"
    if t == "verdict":
        return "fade"
    if t in ("number", "bar"):
        return "push"
    return "fade" if i % 2 else "slide"


def starts(scenes: list[dict]) -> list[float]:
    """Start time (s) of each scene on the final timeline (transitions overlap scenes)."""
    out, t = [], 0
    for i, s in enumerate(scenes):
        if transition_for(s, i) != "none":
            t -= TRANSITION_FRAMES
        out.append(t / FPS)
        t += round(s["seconds"] * FPS)
    return out
