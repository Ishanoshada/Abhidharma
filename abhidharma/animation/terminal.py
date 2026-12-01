import math
import shutil
import textwrap
import time
from ..simulation.models import VithiSimulation

COLOR_THEMES = {
    "ocean": {
        "heading": "96", "border": "34", "object": "94", "process": "36",
        "active": "93", "complete": "92", "pending": "90", "info": "96",
        "panel": "blue",
    },
    "lotus": {
        "heading": "95", "border": "35", "object": "96", "process": "36",
        "active": "93", "complete": "92", "pending": "90", "info": "96",
        "panel": "magenta",
    },
    "forest": {
        "heading": "92", "border": "32", "object": "93", "process": "32",
        "active": "96", "complete": "92", "pending": "90", "info": "33",
        "panel": "green",
    },
    "sunset": {
        "heading": "91", "border": "31", "object": "93", "process": "95",
        "active": "93", "complete": "92", "pending": "90", "info": "96",
        "panel": "red",
    },
    "mono": {
        "heading": "97", "border": "37", "object": "97", "process": "37",
        "active": "97", "complete": "37", "pending": "90", "info": "37",
        "panel": "white",
    },
}

def _validate_theme(theme):
    if theme not in COLOR_THEMES:
        raise ValueError(f"theme must be one of {tuple(COLOR_THEMES)}")

def colorize_text(text, theme="ocean"):
    _validate_theme(theme)
    colors = COLOR_THEMES[theme]
    colored_lines = []
    for index, line in enumerate(text.splitlines()):
        stripped = line.strip()
        if not stripped:
            colored_lines.append(line)
            continue
        if stripped.startswith(("╭", "╰", "├")):
            role = "border"
        elif "▶ " in line:
            role = "active"
        elif "✓ " in line:
            role = "complete"
        elif "· " in line:
            role = "pending"
        elif stripped.startswith(("Object:", "Aramuna:")):
            role = "object"
        elif stripped.startswith(("Refresh:", "Motion speed:", "Gaman wegaya:")):
            role = "info"
        elif stripped[:2].isdigit() and len(stripped) > 2 and stripped[2].isspace():
            role = "process"
        elif index == 0 or "ABHIDHARMA" in stripped:
            role = "heading"
        else:
            role = "process"
        colored_lines.append(f"\033[{colors[role]}m{line}\033[0m")
    return "\n".join(colored_lines)

def _plain_frame(sim, active=None, language="en", context_lines=None,
                 color=False, theme="ocean", max_width=None):
    if language not in {"en", "singlish"}:
        raise ValueError("language must be en or singlish")
    title = sim.title_singlish if language == "singlish" and sim.title_singlish else sim.title
    object_name = (
        sim.object_name_singlish
        if language == "singlish" and sim.object_name_singlish
        else sim.object_name
    )
    object_label = "Aramuna" if language == "singlish" else "Object"
    labels = [m.singlish if language == "singlish" else m.english for m in sim.moments]
    context_lines = list(context_lines or [])
    content_width = max(
        [len(f"▶ {moment.index:02d}. {label}")
         for moment, label in zip(sim.moments, labels)]
        + [len(line) for line in context_lines]
        + [len(title), len(f"{object_label}: {object_name}"), 20]
    )
    if max_width is None:
        max_width = shutil.get_terminal_size(fallback=(80, 24)).columns - 4
    max_width = max(12, max_width)
    width = min(max(24, content_width+4), max_width)
    line_width = width-4
    title_lines = textwrap.wrap(title, width=line_width) or [""]
    object_lines = textwrap.wrap(f"{object_label}: {object_name}", width=line_width) or [""]
    context_lines = [
        wrapped
        for line in context_lines
        for wrapped in (textwrap.wrap(line, width=line_width) or [""])
    ]

    def boxed_line(line):
        return f"│ {line:<{line_width}} │"

    lines = [f"╭{'─'*(width-2)}╮"]
    lines.extend(boxed_line(line) for line in title_lines)
    lines.append(f"├{'─'*(width-2)}┤")
    lines.extend(boxed_line(line) for line in object_lines)
    lines.extend(boxed_line(line) for line in context_lines)
    lines.append(f"├{'─'*(width-2)}┤")
    for i, (m, label) in enumerate(zip(sim.moments, labels)):
        mark = "▶" if i == active else ("✓" if active is not None and i < active else "·")
        prefix = f"{mark} {m.index:02d}. "
        wrapped_label = textwrap.wrap(label, width=max(1, line_width-len(prefix))) or [""]
        for line_index, label_line in enumerate(wrapped_label):
            line_prefix = prefix if line_index == 0 else " " * len(prefix)
            lines.append(boxed_line(line_prefix + label_line))
    lines += [f"╰{'─'*(width-2)}╯"]
    frame = "\n".join(lines)
    return colorize_text(frame, theme) if color else frame

def render(sim: VithiSimulation, language="en", context_lines=None,
           color=True, theme="ocean"):
    if language not in {"en","singlish"}: raise ValueError("language must be en or singlish")
    title = sim.title_singlish if language == "singlish" and sim.title_singlish else sim.title
    door = sim.door_singlish if language == "singlish" and sim.door_singlish else sim.door
    object_name = (
        sim.object_name_singlish
        if language == "singlish" and sim.object_name_singlish
        else sim.object_name
    )
    object_label = "Aramuna" if language == "singlish" else "Object"
    assumptions = (
        sim.assumptions_singlish
        if language == "singlish" and sim.assumptions_singlish is not None
        else sim.assumptions
    )
    lines=[f"{title}  |  {door}",f"{object_label}: {object_name}"]
    if context_lines:
        lines += [""] + list(context_lines)
    for m in sim.moments:
        label=m.singlish if language=="singlish" else m.english
        lines.append(f"{m.index:02d}  {m.pali:<25}  {label}  [{m.function}]")
    if assumptions:
        notes_heading = "Model gana satahan" if language == "singlish" else "Model notes"
        lines += ["",f"{notes_heading}:"] + [f"- {x}" for x in assumptions]
    output = "\n".join(lines)
    return colorize_text(output, theme) if color else output

def play(sim: VithiSimulation, speed=1.0, language="en", stream=None,
         context_lines=None, color=True, theme="ocean"):
    if speed <= 0: raise ValueError("speed must be greater than zero")
    if language not in {"en", "singlish"}:
        raise ValueError("language must be en or singlish")
    _validate_theme(theme)
    import sys
    stream = stream or sys.stdout
    try:
        from rich.console import Console
        from rich.live import Live
        from rich.panel import Panel
        from rich.text import Text
    except ImportError:
        try:
            for i,m in enumerate(sim.moments):
                stream.write("\033[2J\033[H" + _plain_frame(
                    sim, i, language, context_lines, color, theme
                ) + "\n")
                stream.flush()
                time.sleep(0.45/speed)
        except KeyboardInterrupt:
            stream.write("\nAnimation interrupted.\n")
            stream.flush()
        return sim
    console=Console(
        file=stream,
        no_color=not color,
        force_terminal=True if color else None,
        color_system="standard" if color else None,
    )
    delay=0.45/speed

    def frame(active):
        return _plain_frame(
            sim, active, language, context_lines, color, theme,
            max_width=max(12, console.size.width - 4),
        )

    try:
        with Live(Panel(Text.from_ansi(frame(0)),
                  title="ABHIDHARMA · mind-process timeline",
                  border_style=COLOR_THEMES[theme]["panel"], expand=False),
                  console=console, refresh_per_second=12, transient=False) as live:
            for i in range(len(sim.moments)):
                live.update(Panel(
                    Text.from_ansi(frame(i)),
                    title=f"ABHIDHARMA · moment {i+1}/{len(sim.moments)}",
                    border_style=COLOR_THEMES[theme]["panel"],
                    expand=False,
                ))
                time.sleep(delay)
    except KeyboardInterrupt:
        stream.write("\nAnimation interrupted.\n")
        stream.flush()
        return sim
    completion_style = COLOR_THEMES[theme]["panel"] if color else None
    console.print("Completed teaching sequence.", style=completion_style)
    return sim

def play_live(simulation_factory, duration=None, refresh_ms=16, motion_speed=1.0,
              language="en", stream=None, color=True, theme="ocean"):
    if duration is not None and (not math.isfinite(duration) or duration <= 0):
        raise ValueError("duration must be greater than zero")
    if isinstance(refresh_ms, bool) or not isinstance(refresh_ms, int) or refresh_ms < 8:
        raise ValueError("refresh_ms must be an integer of at least 8")
    if not math.isfinite(motion_speed) or motion_speed <= 0:
        raise ValueError("motion_speed must be greater than zero")
    if language not in {"en", "singlish"}:
        raise ValueError("language must be en or singlish")
    _validate_theme(theme)
    import sys
    stream = stream or sys.stdout
    started = time.monotonic()
    refresh_delay = refresh_ms / 1000
    effective_refresh_delay = max(refresh_delay, 1 / 120)
    effective_speed = min(motion_speed, 0.45 / effective_refresh_delay)
    moment_delay = 0.45 / effective_speed
    console = None

    def remaining():
        return None if duration is None else duration - (time.monotonic() - started)

    def speed_text():
        if effective_speed < motion_speed:
            if language == "singlish":
                return f"Gaman wegaya: {motion_speed:g}x | pennana wegaya: {effective_speed:.1f}x"
            return f"Motion speed: {motion_speed:g}x | displayed: {effective_speed:.1f}x"
        if language == "singlish":
            return f"Gaman wegaya: {motion_speed:g}x"
        return f"Motion speed: {motion_speed:g}x"

    def status_lines(context_lines, progress, finished=False):
        if language == "singlish":
            state = "Kala seemawa iwara una" if finished else f"Progress: {progress:3.0%}"
        else:
            state = "Duration reached" if finished else f"Progress: {progress:3.0%}"
        return list(context_lines) + [
            f"Refresh: {refresh_ms} ms | {speed_text()}",
            state,
        ]

    try:
        from rich.console import Console
        from rich.live import Live as RichLive
        from rich.panel import Panel
        from rich.text import Text
    except ImportError:
        RichLive = None

    try:
        sim, context_lines = simulation_factory()
        if RichLive is not None:
            console = Console(
                file=stream,
                no_color=not color,
                force_terminal=True if color else None,
                color_system="standard" if color else None,
            )
            refresh_rate = min(120, 1000 / refresh_ms)

            def paint(index, progress, finished=False):
                frame = _plain_frame(
                    sim, index, language,
                    status_lines(context_lines, progress, finished),
                    color, theme,
                    max_width=max(12, console.size.width - 4),
                )
                title = "ABHIDHARMA · LIVE SIMULATION"
                live.update(Panel(
                    Text.from_ansi(frame),
                    title=title,
                    border_style=COLOR_THEMES[theme]["panel"],
                    expand=False,
                ))

            with RichLive(
                Panel(Text.from_ansi(_plain_frame(
                    sim, 0, language, status_lines(context_lines, 0), color, theme,
                    max_width=max(12, console.size.width - 4),
                )), title="ABHIDHARMA · LIVE SIMULATION",
                    border_style=COLOR_THEMES[theme]["panel"], expand=False),
                console=console,
                refresh_per_second=refresh_rate,
                transient=False,
            ) as live:
                while True:
                    for index in range(len(sim.moments)):
                        moment_started = time.monotonic()
                        while True:
                            time_left = remaining()
                            if time_left is not None and time_left <= 0:
                                paint(index, 1, finished=True)
                                return sim
                            elapsed = time.monotonic() - moment_started
                            progress = min(1.0, elapsed / moment_delay)
                            paint(index, progress)
                            until_next = moment_delay - elapsed
                            if until_next <= 0:
                                break
                            pause = min(refresh_delay, until_next)
                            if time_left is not None:
                                pause = min(pause, time_left)
                            time.sleep(pause)
                    sim, context_lines = simulation_factory()
        else:
            while True:
                for index in range(len(sim.moments)):
                    moment_started = time.monotonic()
                    while True:
                        time_left = remaining()
                        if time_left is not None and time_left <= 0:
                            context = status_lines(context_lines, 1, finished=True)
                            stream.write(
                                "\033[2J\033[H"
                                + _plain_frame(sim, index, language, context, color, theme)
                                + "\n"
                            )
                            stream.flush()
                            return sim
                        elapsed = time.monotonic() - moment_started
                        progress = min(1.0, elapsed / moment_delay)
                        context = status_lines(context_lines, progress)
                        stream.write(
                            "\033[2J\033[H"
                            + _plain_frame(sim, index, language, context, color, theme)
                            + "\n"
                        )
                        stream.flush()
                        until_next = moment_delay - elapsed
                        if until_next <= 0:
                            break
                        pause = min(refresh_delay, until_next)
                        if time_left is not None:
                            pause = min(pause, time_left)
                        time.sleep(pause)
                sim, context_lines = simulation_factory()
    except KeyboardInterrupt:
        if console is not None:
            stop_style = COLOR_THEMES[theme]["panel"] if color else None
            console.print()
            console.print("Live simulation stopped.", style=stop_style)
        else:
            stream.write("\nLive simulation stopped.\n")
            stream.flush()
        return None
