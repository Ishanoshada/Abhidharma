import argparse, json, sys
import math
import random
import shutil
import textwrap
import webbrowser
from dataclasses import asdict
from datetime import datetime
from pathlib import Path
from .api import (
    simulate_eye_vithi, simulate_sense_door_vithi, simulate_mind_door_vithi, simulate_javana,
    simulate_kamma_scenario, simulate_rebirth,
)
from .animation import COLOR_THEMES, colorize_text, render, play, play_live
from .planes import PLANES, PLANE_GROUPS, get_plane

WEBSITE_URL = "https://abhidhamma.ishanoshada.com/"

CLI_EXAMPLES = (
    ("Eye-door process", "Chakkhu dwaraya citta-vithi",
     'abhidharma simulate eye --object "blue lotus" --lang en'),
    ("Mind-door process", "Manodwaraya citta-vithi",
     'abhidharma simulate mind --object "mathakaya" --lang sin'),
    ("Profile example", "Profile udaharanaya",
     'abhidharma simulate profile --name "Demo User" --birthday 2000-01-01 --location "Colombo" --sex female --lang singlish'),
    ("Live simulation", "Live citta-vithi simulation eka",
     "abhidharma simulate live --lang sin --motion-speed 1.5 --refresh-ms 16"),
    ("Javana process", "Javana citta-vithi",
     "abhidharma javan --root alobha --feeling somanassa --lang en"),
    ("Expanded javana explanation", "Javana pahadili kirima",
     "abhidharma javan --expand --lang sin"),
    ("Kamma classification", "Kamma wargikaranaya",
     "abhidharma karma --type kusala --function janaka"),
    ("List the 31 planes", "Bhawa thala 31ma balanna",
     "abhidharma planes"),
    ("Rebirth illustration", "Patisandhi udaharanaya",
     "abhidharma simulate rebirth --to 9 --lang en --expand"),
    ("Explain the model", "Model eka pahadili karanna",
     "abhidharma explain vithi"),
)

def _add_color_arguments(parser, suppress=False):
    color_default = argparse.SUPPRESS if suppress else None
    theme_default = argparse.SUPPRESS if suppress else "ocean"
    color_group = parser.add_mutually_exclusive_group()
    color_group.add_argument(
        "--color", dest="color", action="store_true", default=color_default,
        help="enable terminal colors (enabled by default; ocean theme)",
    )
    color_group.add_argument(
        "--no-color", dest="color", action="store_false", default=color_default,
        help="disable terminal colors",
    )
    parser.add_argument(
        "--theme", choices=tuple(COLOR_THEMES), default=theme_default,
        help="select a color theme (default: ocean)",
    )

def _add_json_arguments(parser, suppress=False):
    json_default = argparse.SUPPRESS if suppress else False
    output_default = argparse.SUPPRESS if suppress else None
    parser.add_argument(
        "--json", dest="json_output", action="store_true", default=json_default,
        help="print structured JSON instead of animation or formatted text",
    )
    parser.add_argument(
        "--output", dest="output_file", metavar="FILE", default=output_default,
        help="write JSON to FILE (combine with --json to also print it)",
    )

def _json_requested(args):
    return args.json_output or args.output_file is not None

def _emit_json(data, args):
    output = json.dumps(data, ensure_ascii=False, indent=2)
    if args.output_file is not None:
        Path(args.output_file).write_text(output + "\n", encoding="utf-8")
        if args.json_output:
            print(output)
        else:
            print(f"JSON saved to {args.output_file}", file=sys.stderr)
    else:
        print(output)

def _color_options(args):
    theme = getattr(args, "theme", None) or "ocean"
    color = getattr(args, "color", None)
    if color is None:
        color = True
    return bool(color), theme

def _print_output(text, color=False, theme="ocean"):
    print(colorize_text(text, theme) if color else text)

def _animation_color_options(color, theme):
    return {"color": color, "theme": theme}

def _parse_birth_date(value):
    for date_format in ("%Y-%m-%d", "%Y/%m/%d"):
        try:
            return datetime.strptime(value, date_format).date()
        except ValueError:
            pass
    raise argparse.ArgumentTypeError("birth date must use YYYY-MM-DD or YYYY/MM/DD")

def _positive_float(value):
    try:
        speed = float(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("speed must be a positive number") from exc
    if not math.isfinite(speed) or speed <= 0:
        raise argparse.ArgumentTypeError("speed must be a positive number")
    return speed

def _display_value(value):
    return "".join(character for character in value if character.isprintable()).strip()

def _parse_plane_number(value):
    try:
        number = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("destination must be a plane number from 1 to 31") from exc
    if not 1 <= number <= 31:
        raise argparse.ArgumentTypeError("destination must be a plane number from 1 to 31")
    return number

def _parse_context_moments(value):
    try:
        count = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("expanded context count must be an integer from 1 to 10") from exc
    if not 1 <= count <= 10:
        raise argparse.ArgumentTypeError("expanded context count must be from 1 to 10")
    return count

def _parse_refresh_ms(value):
    try:
        interval = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            "refresh interval must be an integer from 8 to 2000 milliseconds"
        ) from exc
    if not 8 <= interval <= 2000:
        raise argparse.ArgumentTypeError(
            "refresh interval must be from 8 to 2000 milliseconds"
        )
    return interval

def _parse_language(value):
    language = value.lower()
    aliases = {"e": "en", "s": "singlish", "sin": "singlish"}
    language = aliases.get(language, language)
    if language not in {"en", "singlish"}:
        raise argparse.ArgumentTypeError("language must be en/e or singlish/sin/s")
    return language

def _print_planes(color=False, theme="ocean"):
    lines = []
    for group, (english_group, singlish_group) in PLANE_GROUPS.items():
        lines.append(f"\n{english_group} / {singlish_group}")
        for plane in PLANES:
            if plane.group == group:
                lines.append(
                    f"{plane.number:02d}. {plane.pali} | "
                    f"English: {plane.english} | Singlish: {plane.singlish}"
                )
    _print_output("\n".join(lines), color, theme)

def _choose_plane():
    _print_planes()
    while True:
        try:
            value = input("\nSelect destination number (1-31) > ").strip()
        except EOFError:
            print("No destination selected; use --to 1-31 when running without interactive input.", file=sys.stderr)
            return None
        try:
            return _parse_plane_number(value)
        except argparse.ArgumentTypeError as exc:
            print(exc)

def _rebirth_explanation(destination):
    return (
        f"Explanation (English): Cuti-citta marks the end of the previous life in this "
        f"teaching illustration. Paṭisandhi-citta and then bhavaṅga are shown in the "
        f"user-selected destination: {destination.english}. The destination is chosen "
        "for demonstration; this does not calculate kamma or predict anyone's rebirth.\n"
        f"Vivaranaya (Singlish): Me igena ganeeme cuti chiththaya peradiga jeewithaya "
        f"awasan weema lesa pennanawa. E pasu user thora gath {destination.singlish} "
        "bhawaye patisandhi saha bhawanga chiththa pennanawa. Me thoranawa udaharanayak "
        "pamanai; kamma gananaya karanne ho kenekuge upapaththiya anumaanaya karanne neha."
    )

def _expanded_rebirth_explanation(destination, context_moments):
    english_group, singlish_group = PLANE_GROUPS[destination.group]
    return (
        "Expanded explanation (English)\n"
        f"Selected plane: {destination.number}. {destination.pali} — {destination.english}\n"
        f"Plane group: {english_group}\n"
        "1. Cuti-citta: the final consciousness of the previous existence.\n"
        f"2. Paṭisandhi-citta: the rebirth-linking consciousness in the selected {destination.english}.\n"
        f"3. Bhavaṅga: the life-continuum shown for that new existence in the {destination.english}.\n"
        f"The expanded timeline adds {context_moments} illustrative bhavaṅga moments before cuti-citta and {context_moments} after "
        "the core bhavaṅga moment. These are display windows, not a fixed doctrinal count or measured sequence.\n"
        "The destination was chosen by you. This compact teaching sequence omits the detailed "
        "death process and the conditions for rebirth; it is not a personal prediction.\n\n"
        "Vistarathmaka vivaranaya (Singlish)\n"
        f"Thoragath bhawa thalaya: {destination.number}. {destination.singlish} — {destination.english}\n"
        f"Bhawa thalaye warghaya: {singlish_group} ({english_group})\n"
        "1. Cuti chiththaya: peradiga bhawaye awasan chiththaya.\n"
        f"2. Patisandhi chiththaya: thoragath {destination.singlish} bhawaye upathata sambandha wana chiththaya.\n"
        f"3. Bhawanga chiththaya: aluth {destination.singlish} bhawaye pawathina bhawanga chiththaya lesa mehi pennanawa.\n"
        f"Timeline eke cuti chiththayata pera bhawanga udaharana {context_moments}k saha mul bhawanga chiththayen "
        f"pasu thawa bhawanga udaharana {context_moments}k pennanawa; me sankhya niyatha Abhidhamma gananak nowe.\n"
        "Bawa thalaya oba thora gath ekaki. Me sarala igena ganeeme udaharanayen marana "
        "prakriya saha upapaththiyata balapana siyalu hethu model karanne ho vyakthigatha "
        "anagathayak anumaanaya karanne neha."
    )

def _javana_explanation(language):
    if language == "singlish":
        explanations = [
            "1/7: Pahadili kirimen pasu javana kriyawa arambha karana palamu chiththaya.",
            "2/7: Ema javana kriyawa nawatha sidu karana deweni chiththaya.",
            "3/7: Ema javana kriyawa thunweni waratath digatama gena yana chiththaya.",
            "4/7: Javana run eke madhya kotasa; kriyawa wenas nowe.",
            "5/7: Ema javana kriyawa thawath warayak sidu karana chiththaya.",
            "6/7: Javana run eke awasanata pera thiyana warthamanaya.",
            "7/7: Me igena ganeeme javana run eka awasan karana chiththaya.",
            "1 wana javana: Dittha-dhamma-vedaniya lesa me bhawaye vipaka denna puluwan; avasthawak nolabunoth ahosi wenawa.",
            "2 sita 6 dakwa: Apara-pariyaya-vedaniya lesa pasu bhawawaladi vipaka denna puluwan; eya aniwaryayak nowe.",
            "7 wana javana: Upapajja-vedaniya lesa ilanga bhawaye vipaka denna puluwan; avasthawak nolabunoth ahosi wenawa.",
        ]
        heading = "Javana chiththa pahadili kirima (Singlish)"
        note = "Me chiththa hathama javana kriyawa karana nawatha-nawatha yana avastha; ewa wenas citta warga nowe."
        context = "Me javana avastha manodvara ho panchadvara citta-vithiyak athule sidu we; me udaharanaya manodvara vithiyak."
    else:
        explanations = [
            "1/7: First javana citta; begins the impulsion phase after determining.",
            "2/7: Second occurrence; repeats the same javana function.",
            "3/7: Third occurrence; continues the same impulsion run.",
            "4/7: Middle occurrence in the seven-moment run; the function is unchanged.",
            "5/7: Fifth occurrence; continues the same javana function.",
            "6/7: Sixth occurrence; the penultimate repetition.",
            "7/7: Final occurrence; completes this seven-moment teaching sequence.",
            "First javana: its kamma may yield a result in this life (diṭṭhadhamma-vedanīya); without an opportunity, it becomes ahosi.",
            "Javanas 2–6: their kamma may yield results in later lives (aparāpariya-vedanīya), if supporting conditions arise.",
            "Seventh javana: its kamma may yield a result in the next life (upapajja-vedanīya); without an opportunity, it becomes ahosi.",
        ]
        heading = "Javana moment explanations (English)"
        note = "All seven entries repeat the javana function; they are not seven different kinds of citta."
        context = "Javana occurs within a mind-door or five-door citta-vīthi; this illustration uses a mind-door process."
    return "\n".join([heading, *explanations, note, context])

def _three_characteristics_explanation(language):
    if language == "singlish":
        return "\n".join([
            "Anicca, dukkha saha anatta (Singlish)",
            "Anicca (aniyathaya): Paccaya nisa hadena sankhatha dhamma, citta ekakuth athuluwa, upaduna pasu niruddha we. Ewa ekama widiyata thaba ganna ho sampurnayen palanaya karanna ba.",
            "Dukkha (asathutudaayaka bawa): Wenas wana dewalin sthira suwayak labaganna ba. Ewa 'mama' ho 'mage' kiyala allagena sitima dukkha gena dei. Avijjava nisa anicca saha anatta swabhawaya nodakina vita thanhawa saha upadanaya athi wenawa; ewa dukkha digatama pawathimata hethu wenawa.",
            "Anatta (sthira athmayak nathi bawa): Panchakkhandhaya athule wenama, sthira himikariyek ho palanaya karana 'mama' kenek hoyaganna ba. Nama saha rupa kriyawan ikmanin ipadina saha niruddha wana hethu-phala peliyak nisa ekama 'mama' kenek innawa wage penenna puluwan. Samaja vyawaharaye 'mama' kiyala kiwwath, eya wenas nowena sthira athmayak nowe.",
            "Maga: Ariya ashtangika margaya anuwa dhamma igena sil, samadhi saha pragnawa wadi karana vita mithya ditthiya saha thanhawa duru wenawa. Sotapanna bawayata pathweemen sakkaya ditthiya binde; arahath bawayedi lobha, dosa saha moha sampurnayen niruddha we. Sotapanna ho arahath nowima thaniyama dukkhata hethuwak nowe; avijjava saha thanhawa dukkha pawathimata hethu wana karunu.",
        ])
    return "\n".join([
        "The three characteristics: anicca, dukkha, anatta (English)",
        "Anicca (impermanence): Conditioned phenomena, including each citta, arise due to conditions and cease. They cannot be kept unchanged or brought fully under our control.",
        "Dukkha (unsatisfactoriness): Changing things cannot provide lasting security. When ignorance (avijja) obscures their nature, craving and attachment lead us to cling to them as 'I' or 'mine', sustaining dukkha.",
        "Anatta (not-self): No permanent, independent owner or controller can be found in the five aggregates. Because mental and physical processes arise and cease rapidly in a causal sequence, they can seem like one continuous 'I'. Conventional person-language is useful, but it does not point to an unchanging self.",
        "The path: Understanding developed through the Noble Eightfold Path weakens wrong view and craving. Stream-entry removes identity view; arahantship ends greed, hatred, and delusion. Not attaining stream-entry or arahantship is not, by itself, the cause of dukkha; ignorance and craving are important conditions that sustain it.",
    ])

def _sources_and_accuracy(language):
    if language == "singlish":
        return "\n".join([
            "Niwaradi bawa saha moola dharma srotas",
            "Me Abhidhamma upakarana sarala igena ganeeme model ekak pamanai. Mehi data, Pali nama, transliteration saha vivarana waradi ho apoorna wenna puluwan; ewa canonical dharmaya lesa piliganna epa.",
            "Dharma karunu moola Theravada Pali Tipitaka, wishwasa kala sanskarana saha Dhamma danuma athi guruwarun samaga pariksha karanna.",
            "Chaṭṭha Saṅgāyana Pali Tipitaka: https://www.tipitaka.org/",
            "Pali texts saha anuwada: https://suttacentral.net/",
            "Me project eke moola poth: Rērukāne Candavimala Thero, Abhidharmaye Mūlika Karuṇu saha Abhidharma Mārga.",
        ])
    return "\n".join([
        "Accuracy and primary Dhamma sources",
        "This is a simplified educational model. Its data, Pāli terms, transliterations, and explanations may contain errors or omissions; do not treat its output as canonical doctrine.",
        "Verify doctrinal points against the original Theravāda Pāli Tipiṭaka, trusted editions or translations, and knowledgeable teachers.",
        "Chaṭṭha Saṅgāyana Pāli Tipiṭaka: https://www.tipitaka.org/",
        "Pāli texts and translations: https://suttacentral.net/",
        "This project's source books: Rērukāne Candavimala Thero, Abhidharmaye Mūlika Karuṇu and Abhidharma Mārga.",
    ])

def _cli_examples(language):
    singlish = language == "singlish"
    heading = (
        "CLI command udaharana 10k" if singlish
        else "10 example CLI commands"
    )
    terminal_width = max(
        20, shutil.get_terminal_size(fallback=(80, 24)).columns
    )
    lines = [heading]
    for index, (english_label, singlish_label, command) in enumerate(CLI_EXAMPLES, 1):
        label = singlish_label if singlish else english_label
        lines.append(f"{index}. {label}")
        lines.extend(textwrap.wrap(
            f"   {command}",
            width=terminal_width,
            subsequent_indent="      ",
            break_long_words=False,
            break_on_hyphens=False,
        ))
    return "\n".join(lines)

def _profile_context(args):
    now = datetime.now().astimezone().isoformat(timespec="seconds")
    name = _display_value(args.name) if args.name else ""
    location = _display_value(args.location) if args.location else ""
    if args.language == "singlish":
        lines = ["Profile thorathuru (penweema pamanai)"]
        if name:
            lines.append(f"Nama: {name}")
        if args.birth_date:
            lines.append(f"Upan dinaya: {args.birth_date.isoformat()}")
        if location:
            lines.append(f"Sthaanaya: {location}")
        if args.sex == "male":
            lines.append("Rupa udaharanaya: pirimi — purisa-bhawa rupa")
        elif args.sex == "female":
            lines.append("Rupa udaharanaya: gehenu — itthi-bhawa rupa")
        lines.extend([
            f"Run kala local welaawa: {now}",
            "Me thorathuru walin citta, kamma, gathi ho anagathaya anumaanaya karanne neha.",
        ])
    else:
        lines = ["Profile details (display only)"]
        if name:
            lines.append(f"Name: {name}")
        if args.birth_date:
            lines.append(f"Birth date: {args.birth_date.isoformat()}")
        if location:
            lines.append(f"Location: {location}")
        if args.sex == "male":
            lines.append("Rupa example: male — purisa-bhāva-rūpa")
        elif args.sex == "female":
            lines.append("Rupa example: female — itthi-bhāva-rūpa")
        lines.extend([
            f"Local run time: {now}",
            "Profile details do not determine or predict citta, kamma, personality, or future events.",
        ])
    return lines

def _live_simulation_factory(language):
    door_data = {
        "eye": (
            "eye door", "chakkhu dwaraya",
            [("visible form", "penena rupa"), ("blue lotus", "nil manel")],
        ),
        "ear": (
            "ear door", "sota dwaraya",
            [("sound", "saddaya"), ("birdsong", "pakshi handa")],
        ),
        "nose": (
            "nose door", "ghana dwaraya",
            [("odour", "gandhaya"), ("fragrance", "sugandhaya")],
        ),
        "tongue": (
            "tongue door", "jivha dwaraya",
            [("flavour", "rasaya"), ("sweet taste", "mihiri rasa")],
        ),
        "body": (
            "body door", "kaya dwaraya",
            [("tangible object", "phottabba aramunaya"), ("warmth", "ushnathwaya")],
        ),
        "mind": (
            "mind door", "manodwaraya",
            [("mental object", "mano aramunaya"), ("memory", "mathakaya")],
        ),
    }
    doors = tuple(door_data)
    state = {"next_door": random.choice(doors), "iteration": 0}
    singlish = language == "singlish"

    def next_simulation():
        current_door = state["next_door"]
        target_door = random.choice(doors)
        state["next_door"] = target_door
        state["iteration"] += 1
        english_name, singlish_name, objects = door_data[current_door]
        object_english, object_singlish = random.choice(objects)
        object_name = object_singlish if singlish else object_english
        if current_door == "mind":
            sim = simulate_mind_door_vithi(object_name)
        else:
            sim = simulate_sense_door_vithi(current_door, object_name)
        target_name = door_data[target_door][1 if singlish else 0]
        if singlish:
            context = [
                f"Jeevitha udaharanaye citta-vithi ankaya: {state['iteration']}",
                f"Arambhaka dwaraya: random lesa thoragath {singlish_name}",
                f"Ilangata target dwaraya: random lesa thoragath {target_name}",
                "Me random dakweema igena ganeeme udaharanayak pamanai; vyakthigatha jeewitha flow ekak nowe.",
            ]
        else:
            context = [
                f"Illustrative process number: {state['iteration']}",
                f"Random starting door: {english_name}",
                f"Next randomized target door: {target_name}",
                "Random selections are teaching examples, not a model of anyone's actual life or citta stream.",
            ]
        return sim, context

    return next_simulation

def _dashboard(language="en", color=False, theme="ocean"):
    singlish = language == "singlish"
    lines = [
        "\n  A B H I D H A R M A   /   Abhidhamma simulator",
        "  ───────────────────────────────────────────────",
    ]
    if singlish:
        lines.extend([
            "  1  Chakkhu dwaraya citta-vithi",
            "  2  Manodwaraya citta-vithi",
            "  3  Javana chiththa 7",
            "  4  Kamma wargikaranaya",
            "  5  Model eka pahadili kirima",
            "  6  Anicca, anathma saha dukkha pahadili kirima",
            "  7  Abhidhamma website eka open kirima",
            "  8  Citta-vithi live simulation (Ctrl-C eken nawathwanna)",
            "  9  CLI command udaharana",
            "  10 Dharma srotas saha niwaradi bawa",
            "  q  Iwath wenna",
        ])
    else:
        lines.extend([
            "  1  Eye-door citta-vīthi",
            "  2  Mind-door citta-vīthi",
            "  3  Seven javana moments",
            "  4  Kamma classification",
            "  5  Explain the model",
            "  6  Explain anicca, anatta and dukkha",
            "  7  Open the Abhidhamma website",
            "  8  Live simulation (Ctrl-C to stop)",
            "  9  CLI command examples",
            "  10 Sources and accuracy notes",
            "  q  Quit",
        ])
    _print_output("\n".join(lines), color, theme)
    try:
        prompt = "\n  Thoraganna > " if singlish else "\n  Select > "
        choice=input(colorize_text(prompt, theme) if color else prompt).strip().lower()
    except KeyboardInterrupt:
        print("\nDashboard cancelled.")
        return 130
    if choice=="1":
        prompt = "  Penena aramuna [nil manel] > " if singlish else "  Visible object [blue lotus] > "
        obj=input(colorize_text(prompt, theme) if color else prompt).strip() or ("nil manel" if singlish else "blue lotus")
        sim=simulate_eye_vithi(obj)
    elif choice=="2":
        prompt = "  Mano aramuna [mathakaya] > " if singlish else "  Mental object [memory] > "
        obj=input(colorize_text(prompt, theme) if color else prompt).strip() or ("mathakaya" if singlish else "memory")
        sim=simulate_mind_door_vithi(obj)
    elif choice=="3":
        sim=simulate_javana()
    elif choice=="4":
        _print_output(json.dumps(simulate_kamma_scenario(),ensure_ascii=False,indent=2), color, theme)
        return 0
    elif choice=="5":
        if singlish:
            _print_output(
                "  Citta-vithi, javana saha kamma igena ganeemata me upakarana hadala thiyenne.\n"
                "  Meeka brain simulator ekak ho personal kamma anumaanaya karana upakarana yak nowe.",
                color, theme,
            )
        else:
            _print_output(
                "  A teaching simulator of citta-vīthi, javana and kamma categories.\n"
                "  It is not a brain simulator or a tool for predicting personal kamma.",
                color, theme,
            )
        return 0
    elif choice=="6":
        _print_output(_three_characteristics_explanation(language), color, theme)
        return 0
    elif choice=="7":
        opened = webbrowser.open(WEBSITE_URL)
        if language == "singlish":
            message = (
                f"Website eka browser eke open kala: {WEBSITE_URL}"
                if opened else
                f"Browser eka open karanna bari una. Me link eka visit karanna: {WEBSITE_URL}"
            )
        else:
            message = (
                f"Opened the website in your browser: {WEBSITE_URL}"
                if opened else
                f"Could not open a browser. Visit this link: {WEBSITE_URL}"
            )
        _print_output(message, color, theme)
        return 0 if opened else 1
    elif choice=="8":
        play_live(
            _live_simulation_factory(language),
            language=language,
            color=color,
            theme=theme,
        )
        return 0
    elif choice=="9":
        _print_output(_cli_examples(language), color, theme)
        return 0
    elif choice=="10":
        _print_output(_sources_and_accuracy(language), color, theme)
        return 0
    else:
        return 0
    play(sim, language=language, **_animation_color_options(color, theme))
    if choice=="3":
        _print_output(_javana_explanation(language), color, theme)
    return 0

def main(argv=None):
    p=argparse.ArgumentParser(prog="abhidharma",description="Abhidhamma mind-process learning simulator")
    p.add_argument("--plain",action="store_true",help="print static output; do not animate")
    _add_color_arguments(p)
    _add_json_arguments(p)
    p.add_argument("--lang","--language",dest="language",type=_parse_language,
                   choices=["en","singlish"],default=None,
                   help="dashboard/output language: en/e or singlish/sin/s")
    sub=p.add_subparsers(dest="command")
    s=sub.add_parser("simulate"); _add_color_arguments(s, suppress=True)
    _add_json_arguments(s, suppress=True)
    ss=s.add_subparsers(dest="door",required=True)
    for door in ("eye","mind"):
        q=ss.add_parser(door); _add_color_arguments(q, suppress=True)
        _add_json_arguments(q, suppress=True)
        q.add_argument("--object",default=None)
        q.add_argument("--javana",choices=["kusala","akusala","kiriya"],default="kusala")
        q.add_argument("--feeling",choices=["somanassa","upekkha","domanassa"],default="upekkha")
        q.add_argument("--lang", "--language", dest="language", type=_parse_language,
                       choices=["en","singlish"],default=argparse.SUPPRESS,
                       help="output language: en/e or singlish/sin/s")
    rebirth=ss.add_parser("rebirth",help="illustrate a user-selected transition among the 31 planes")
    rebirth.add_argument("--to",dest="destination",type=_parse_plane_number,
                         metavar="1-31",help="destination number; omit to list planes and choose interactively")
    rebirth.add_argument("--lang","--language",dest="language",type=_parse_language,
                         choices=["en","singlish"],default=argparse.SUPPRESS,
                         help="animation language: en/e or singlish/sin/s")
    rebirth.add_argument("--speed",type=_positive_float,default=1.0,
                         help="animation speed; values below 1 are slower")
    rebirth.add_argument("--expand",nargs="?",const=2,default=0,type=_parse_context_moments,
                         metavar="1-10",
                         help="add this many illustrative bhavaṅga moments on each side (default: 2) and print details")
    _add_color_arguments(rebirth, suppress=True)
    _add_json_arguments(rebirth, suppress=True)
    profile=ss.add_parser("profile",help="animate a process with optional, display-only profile context")
    _add_color_arguments(profile, suppress=True)
    _add_json_arguments(profile, suppress=True)
    profile.add_argument("--name")
    profile.add_argument("--birth-date","--birthday",dest="birth_date",type=_parse_birth_date,
                         help="optional date in YYYY-MM-DD or YYYY/MM/DD format")
    profile.add_argument("--location",help="optional free-text location")
    profile.add_argument("--sex",choices=["male","female"],
                         help="optional, explicitly selected rupa example; never inferred")
    profile.add_argument("--door",dest="process_door",choices=["eye","mind"],default="eye")
    profile.add_argument("--object",default=None)
    profile.add_argument("--javana",choices=["kusala","akusala","kiriya"],default="kusala")
    profile.add_argument("--feeling",choices=["somanassa","upekkha","domanassa"],default="upekkha")
    profile.add_argument("--lang","--language",dest="language",type=_parse_language,
                         choices=["en","singlish"],default=argparse.SUPPRESS,
                         help="output language: en/e or singlish/sin/s")
    profile.add_argument("--speed",type=_positive_float,default=1.0,
                         help="animation speed; values below 1 are slower")
    live=ss.add_parser("live",help="continuously simulate randomly selected door processes")
    _add_color_arguments(live, suppress=True)
    _add_json_arguments(live, suppress=True)
    live.add_argument("--duration",type=_positive_float,
                      help="optional run duration in seconds; otherwise run until Ctrl-C")
    live.add_argument("--refresh-ms",type=_parse_refresh_ms,default=16,
                      help="display refresh interval in milliseconds (8-2000; default: 16)")
    live.add_argument("--motion-speed",type=_positive_float,default=1.0,
                      help="citta-moment motion multiplier; default: 1.0")
    live.add_argument("--lang","--language",dest="language",type=_parse_language,
                      choices=["en","singlish"],default=argparse.SUPPRESS,
                      help="display language: en/e or singlish/sin/s")
    k=sub.add_parser("karma"); _add_color_arguments(k, suppress=True)
    _add_json_arguments(k, suppress=True)
    k.add_argument("--type",choices=["kusala","akusala"],default="kusala")
    k.add_argument("--function",choices=["janaka","upatthambhaka","upapilaka","upaghataka"],default="janaka")
    k.add_argument("--order",choices=["garuka","asanna","acinna","katatta"],default="garuka")
    k.add_argument("--time",choices=["ditthadhamma","upapajja","aparapariya","ahosi"],default="ditthadhamma")
    j=sub.add_parser("javan"); _add_color_arguments(j, suppress=True)
    _add_json_arguments(j, suppress=True)
    j.add_argument("--root",choices=["lobha","dosa","moha","alobha","adosa","amoha","none"],default="alobha")
    j.add_argument("--type",choices=["kusala","akusala","kiriya"],default="kusala")
    j.add_argument("--feeling",choices=["somanassa","upekkha","domanassa"],default="upekkha")
    j.add_argument("--lang", "--language", dest="language", type=_parse_language,
                   choices=["en","singlish"],default=argparse.SUPPRESS,
                   help="output language: en/e or singlish/sin/s")
    j.add_argument("--expand",action="store_true",
                   help="explain the role of each of the seven javana moments")
    planes=sub.add_parser("planes",help="list all 31 planes in English and Singlish")
    _add_color_arguments(planes, suppress=True)
    _add_json_arguments(planes, suppress=True)
    e=sub.add_parser("explain")
    _add_color_arguments(e, suppress=True)
    _add_json_arguments(e, suppress=True)
    e.add_argument("topic",choices=["vithi","javana","kamma","rebirth"])
    args=p.parse_args(argv)
    language=getattr(args,"language",None) or "en"
    color, theme = _color_options(args)
    if not args.command:
        if _json_requested(args):
            p.error("--json and --output require a command")
        return _dashboard(language, color, theme)
    if args.command=="simulate":
        if args.door=="rebirth":
            destination_number=args.destination
            if destination_number is None:
                destination_number=_choose_plane()
                if destination_number is None:
                    return 2
            plane=get_plane(destination_number)
            sim=simulate_rebirth(
                destination_number,
                expand=bool(args.expand),
                context_moments=args.expand or 5,
            )
            explanation = (
                _expanded_rebirth_explanation(plane, args.expand)
                if args.expand else _rebirth_explanation(plane)
            )
            if _json_requested(args):
                _emit_json({
                    "simulation": sim.to_dict(),
                    "explanation": explanation,
                }, args)
                return 0
            if args.plain:
                print(render(sim, language, color=color, theme=theme))
            else:
                play(sim, speed=args.speed, language=language,
                     **_animation_color_options(color, theme))
            _print_output(explanation, color, theme)
        elif args.door=="profile":
            obj=args.object or ("visible form" if args.process_door=="eye" else "mental object")
            sim=(simulate_eye_vithi if args.process_door=="eye" else simulate_mind_door_vithi)(obj,args.javana,args.feeling)
            context_lines=_profile_context(args)
            if _json_requested(args):
                _emit_json({
                    "simulation": sim.to_dict(),
                    "context": context_lines,
                }, args)
                return 0
            if args.plain:
                print(render(
                    sim, language, context_lines, color=color, theme=theme
                ))
            else:
                play(sim, speed=args.speed, language=language,
                     context_lines=context_lines,
                     **_animation_color_options(color, theme))
        elif args.door=="live":
            if _json_requested(args):
                p.error("live simulation cannot be combined with --json or --output")
            if args.plain:
                p.error("--plain cannot be used with the continuously animated live simulation")
            play_live(
                _live_simulation_factory(language),
                duration=args.duration,
                refresh_ms=args.refresh_ms,
                motion_speed=args.motion_speed,
                language=language,
                **_animation_color_options(color, theme),
            )
        else:
            obj=args.object or ("visible form" if args.door=="eye" else "mental object")
            sim=(simulate_eye_vithi if args.door=="eye" else simulate_mind_door_vithi)(obj,args.javana,args.feeling)
            if _json_requested(args):
                _emit_json(sim.to_dict(), args)
                return 0
            if args.plain:
                print(render(sim, language, color=color, theme=theme))
            else:
                play(sim, language=language,
                     **_animation_color_options(color, theme))
    elif args.command=="karma":
        _emit_json(
            simulate_kamma_scenario(args.type,args.function,args.order,args.time),
            args,
        )
    elif args.command=="planes":
        if _json_requested(args):
            _emit_json([asdict(plane) for plane in PLANES], args)
        else:
            _print_planes(color, theme)
    elif args.command=="javan":
        sim=simulate_javana(args.type,args.root,args.feeling)
        if _json_requested(args):
            payload = {"simulation": sim.to_dict()}
            if args.expand:
                payload["explanation"] = _javana_explanation(language)
            _emit_json(payload, args)
        else:
            print(render(sim, language, color=color, theme=theme))
            if args.expand:
                _print_output(_javana_explanation(language), color, theme)
    elif args.command=="explain":
        texts={
          "vithi":"Citta-vīthi is a sequence of cittas performing distinct functions. The sense-door template demonstrates adverting, sense consciousness, receiving, investigating, determining, javana, optional registration and bhavaṅga.",
          "javana":"Javana is the impulsion function. In the illustrated ordinary process it runs for seven moments. The ethical class is an explicit scenario input.",
          "kamma":"Kamma is classified by function, order of result-giving, and time of result. These categories are doctrinal descriptions, not a personal prediction system.",
          "rebirth":"The rebirth command is a compact educational transition with an explicitly selected destination among 31 planes. It does not infer a real rebirth or model all causal conditions."
        }
        if _json_requested(args):
            _emit_json({"topic": args.topic, "text": texts[args.topic]}, args)
        else:
            _print_output(texts[args.topic], color, theme)
    return 0

if __name__=="__main__":
    raise SystemExit(main())
