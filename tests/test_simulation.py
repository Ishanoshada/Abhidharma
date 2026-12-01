import os
import json
import pytest
from io import StringIO
from abhidharma import (
    simulate_eye_vithi, simulate_sense_door_vithi, simulate_mind_door_vithi, simulate_javana,
    classify_kamma, simulate_kamma_scenario, simulate_rebirth, PLANES,
)
from abhidharma.animation.terminal import COLOR_THEMES, _plain_frame, render
from abhidharma.animation.terminal import play, play_live
from abhidharma.cli import _cli_examples, _live_simulation_factory, main

def test_eye_sequence_has_seven_javana_and_two_registration():
    sim=simulate_eye_vithi("lotus")
    assert len([m for m in sim.moments if m.name=="javana"])==7
    assert len([m for m in sim.moments if m.name=="tadārammaṇa"])==2

def test_eye_sequence_order():
    sim=simulate_eye_vithi()
    names=[m.name for m in sim.moments]
    assert names[:3]==["atīta-bhavaṅga","bhavaṅga-calana","bhavaṅgupaccheda"]
    assert names[3]=="pañcadvārāvajjana"
    assert names[-1]=="bhavaṅga-return"

def test_all_five_sense_doors_build_their_own_consciousness():
    expected = {
        "eye": "Eye-consciousness",
        "ear": "Ear-consciousness",
        "nose": "Nose-consciousness",
        "tongue": "Tongue-consciousness",
        "body": "Body-consciousness",
    }
    for door, english_label in expected.items():
        sim = simulate_sense_door_vithi(door)
        assert sim.moments[4].english == english_label
        assert len(sim.moments) == 18
    with pytest.raises(ValueError):
        simulate_sense_door_vithi("mind")

def test_singlish_eye_sequence_uses_sinhala_pronunciation():
    sim=simulate_eye_vithi()
    assert [m.singlish for m in sim.moments[:8]] == [
        "Athitha bhawanga chiththaya",
        "Bhawanga chalanaya",
        "Bhawanga upachchhedhaya",
        "Panchadwarawajjanaya",
        "Chakkhu vinnanaya",
        "Sampatichchanaya",
        "Santhiranaya",
        "Votthapanaya",
    ]
    assert sim.moments[8].singlish=="Javana chiththaya"
    assert sim.moments[15].singlish=="Thadarammana chiththaya"
    assert sim.moments[-1].singlish=="Nawatha bhawanga thathwayata pathweema"

def test_animated_frame_uses_selected_language():
    sim=simulate_eye_vithi()
    english_frame=_plain_frame(sim, 0, "en")
    assert "Past life-continuum" in english_frame
    singlish_frame=_plain_frame(sim, 0, "singlish")
    assert "Athitha bhawanga chiththaya" in singlish_frame
    assert "Past life-continuum" not in singlish_frame
    assert len({len(line) for line in singlish_frame.splitlines()}) == 1

def test_animated_frame_reflows_to_available_terminal_width():
    frame = _plain_frame(
        simulate_eye_vithi(),
        0,
        "singlish",
        ["Context note that is deliberately long enough to wrap on a narrow terminal."],
        max_width=40,
    )
    lines = frame.splitlines()
    assert max(map(len, lines)) == 40
    assert len({len(line) for line in lines}) == 1
    content = " ".join(
        line[2:-2].strip() for line in lines if line.startswith("│")
    )
    assert "deliberately long enough to wrap" in content

def test_animated_play_defaults_to_ocean_and_completes(monkeypatch):
    monkeypatch.setattr("abhidharma.animation.terminal.time.sleep", lambda _delay: None)
    output = StringIO()
    play(simulate_eye_vithi(), stream=output)
    assert "\033[34m" in output.getvalue()
    assert "Completed teaching sequence." in output.getvalue()

def test_cli_uses_ocean_by_default_and_allows_disabling_colors(capsys, monkeypatch):
    sim = simulate_eye_vithi()
    assert "\033[" not in render(sim, color=False)
    assert "\033[96m" in render(sim)
    themed_outputs = [
        render(sim, color=True, theme=theme)
        for theme in COLOR_THEMES
    ]
    assert all("\033[" in output for output in themed_outputs)
    assert len({output.splitlines()[0].split("m", 1)[0] for output in themed_outputs}) == 5
    assert "\033[96m" in render(sim, color=True)

    assert main(["--plain", "simulate", "eye"]) == 0
    assert "\033[96m" in capsys.readouterr().out
    assert main(["--plain", "simulate", "eye", "--no-color"]) == 0
    assert "\033[" not in capsys.readouterr().out
    assert main(["explain", "vithi"]) == 0
    assert "\033[96m" in capsys.readouterr().out
    assert main(["explain", "vithi", "--theme", "sunset"]) == 0
    assert "\033[91m" in capsys.readouterr().out
    assert main(["explain", "vithi", "--no-color"]) == 0
    assert "\033[" not in capsys.readouterr().out

    monkeypatch.setattr("builtins.input", lambda _prompt: "q")
    assert main([]) == 0
    assert "\033[" in capsys.readouterr().out

def test_live_simulation_defaults_to_ocean_colors(monkeypatch):
    captured = {}
    monkeypatch.setattr(
        "abhidharma.cli.play_live",
        lambda _factory, **options: captured.update(options),
    )
    assert main(["simulate", "live", "--duration", "1"]) == 0
    assert captured["color"] is True
    assert captured["theme"] == "ocean"
    assert captured["refresh_ms"] == 16

def test_simulation_can_select_a_non_default_theme(capsys):
    assert main(["--plain", "simulate", "eye", "--theme", "lotus"]) == 0
    assert "\033[95m" in capsys.readouterr().out

def test_cli_no_color_option_is_passed_to_animation(monkeypatch):
    captured = {}
    monkeypatch.setattr(
        "abhidharma.cli.play",
        lambda _simulation, **options: captured.update(options),
    )
    assert main(["simulate", "eye", "--no-color"]) == 0
    assert captured["color"] is False

def test_cli_json_prints_simulation_without_animation(capsys, monkeypatch):
    monkeypatch.setattr(
        "abhidharma.cli.play",
        lambda *_args, **_kwargs: pytest.fail("JSON output must not animate"),
    )
    assert main(["simulate", "eye", "--json"]) == 0
    output = capsys.readouterr().out
    data = json.loads(output)
    assert data["title"] == "Pañcadvāra Cakkhu-vīthi (teaching pattern)"
    assert len(data["moments"]) == 18
    assert "assumptions" in data
    assert "\033[" not in output

def test_cli_json_can_save_or_print_and_save(tmp_path, capsys):
    output_file = tmp_path / "eye.json"
    assert main([
        "simulate", "eye", "--output", str(output_file),
    ]) == 0
    captured = capsys.readouterr()
    saved_data = json.loads(output_file.read_text(encoding="utf-8"))
    assert len(saved_data["moments"]) == 18
    assert captured.out == ""
    assert "JSON saved to" in captured.err

    rebirth_file = tmp_path / "rebirth.json"
    assert main([
        "--json", "simulate", "rebirth", "--to", "9",
        "--output", str(rebirth_file),
    ]) == 0
    captured = capsys.readouterr()
    printed_data = json.loads(captured.out)
    assert json.loads(rebirth_file.read_text(encoding="utf-8")) == printed_data
    assert printed_data["simulation"]["object_name"] == "Contented deva realm"
    assert "explanation" in printed_data

def test_cli_json_serializes_profile_javana_kamma_and_explanation(capsys):
    assert main([
        "simulate", "profile", "--name", "Demo", "--json",
    ]) == 0
    profile = json.loads(capsys.readouterr().out)
    assert profile["simulation"]["moments"]
    assert any("Name: Demo" in line for line in profile["context"])

    assert main(["javan", "--expand", "--json"]) == 0
    javana = json.loads(capsys.readouterr().out)
    assert len(javana["simulation"]["moments"]) == 7
    assert "explanation" in javana

    assert main(["karma", "--json"]) == 0
    kamma = json.loads(capsys.readouterr().out)
    assert "result_time" in kamma

    assert main(["explain", "vithi", "--json"]) == 0
    explanation = json.loads(capsys.readouterr().out)
    assert explanation["topic"] == "vithi"
    assert "Citta-vīthi" in explanation["text"]

def test_cli_json_supports_catalogue_and_rejects_live(capsys):
    assert main(["planes", "--json"]) == 0
    assert len(json.loads(capsys.readouterr().out)) == 31

    with pytest.raises(SystemExit) as exc_info:
        main(["simulate", "live", "--json"])
    assert exc_info.value.code == 2
    assert "live simulation cannot be combined" in capsys.readouterr().err

def test_other_commands_use_ocean_colors_by_default(capsys):
    assert main(["explain", "vithi"]) == 0
    assert "\033[96m" in capsys.readouterr().out

    assert main(["planes"]) == 0
    assert "\033[" in capsys.readouterr().out

def test_live_progress_defaults_to_ocean_and_supports_plain_output():
    factory = lambda: (simulate_eye_vithi(), ["Illustrative process number: 1"])
    colored = StringIO()
    play_live(factory, duration=0.01, refresh_ms=16, stream=colored)
    assert "\033[34m" in colored.getvalue()
    assert "Elapsed:" not in colored.getvalue()
    assert "Gatha welaawa" not in colored.getvalue()

    plain = StringIO()
    play_live(factory, duration=0.01, refresh_ms=16, stream=plain, color=False)
    assert "Past life-continuum" in plain.getvalue()
    assert "\033[" not in plain.getvalue()


def test_profile_cli_displays_supplied_context_without_changing_process(capsys):
    main([
        "--plain", "simulate", "profile",
        "--name", "Demo User",
        "--birthday", "2006/07/06",
        "--location", "Sri Lanka",
        "--sex", "male",
        "--lang", "singlish",
    ])
    output=capsys.readouterr().out
    assert "Nama: Demo User" in output
    assert "Upan dinaya: 2006-07-06" in output
    assert "Sthaanaya: Sri Lanka" in output
    assert "purisa-bhawa rupa" in output
    assert "Run kala local welaawa:" in output
    assert "Profile details" not in output
    assert "citta, kamma" in output
    assert "Athitha bhawanga chiththaya" in output

def test_mind_door():
    sim=simulate_mind_door_vithi("memory")
    assert sim.door=="mano / mind"
    assert sum(m.name=="javana" for m in sim.moments)==7

def test_bad_javana_class_rejected():
    with pytest.raises(ValueError):
        simulate_eye_vithi(javana="random")

def test_kamma_taxonomies():
    c=classify_kamma("akusala","upapilaka","asanna","upapajja")
    assert c.function_pali=="Upapīḷaka-kamma"
    assert c.order_key=="asanna"

def test_default_kamma_api_and_scenario():
    assert classify_kamma().time_key=="ditthadhamma"
    assert simulate_kamma_scenario()["result_time"]["key"]=="ditthadhamma"

def test_dashboard_kamma_option_uses_valid_default(capsys, monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _prompt: "4")
    assert main([])==0
    assert "Kamma classification scenario" in capsys.readouterr().out

def test_singlish_dashboard_global_language_and_javana_explanations(capsys, monkeypatch):
    seen_languages=[]
    monkeypatch.setattr("builtins.input", lambda _prompt: "3")
    monkeypatch.setattr(
        "abhidharma.cli.play",
        lambda _sim, language="en", **_options: seen_languages.append(language),
    )
    assert main(["--lang","sin"])==0
    output=capsys.readouterr().out
    assert "Javana chiththa 7" in output
    assert "Javana chiththa pahadili kirima (Singlish)" in output
    assert "7/7:" in output
    assert seen_languages==["singlish"]

def test_dashboard_explains_three_characteristics_in_english_and_singlish(capsys, monkeypatch):
    choices = iter(["6", "6"])
    monkeypatch.setattr("builtins.input", lambda _prompt: next(choices))

    assert main([]) == 0
    english = capsys.readouterr().out
    assert "Anicca (impermanence)" in english
    assert "No permanent, independent owner or controller" in english
    assert "causal sequence" in english
    assert "ignorance and craving" in english
    assert "Not attaining stream-entry or arahantship is not, by itself, the cause" in english

    assert main(["--lang", "sin"]) == 0
    singlish = capsys.readouterr().out
    assert "Anicca, dukkha saha anatta (Singlish)" in singlish
    assert singlish.index("Anicca (aniyathaya)") < singlish.index("Dukkha (asathutudaayaka bawa)")
    assert singlish.index("Dukkha (asathutudaayaka bawa)") < singlish.index("Anatta (sthira athmayak nathi bawa)")
    assert "'mama' kenek hoyaganna ba" in singlish
    assert "Nama saha rupa kriyawan ikmanin ipadina saha niruddha wana" in singlish
    assert "Avijjava" in singlish
    assert "Sotapanna ho arahath nowima thaniyama dukkhata hethuwak nowe" in singlish

def test_dashboard_live_simulation_option_uses_selected_language_and_theme(monkeypatch):
    captured = {}
    monkeypatch.setattr("builtins.input", lambda _prompt: "8")

    def fake_play_live(factory, **options):
        captured.update(options)
        captured["simulation"], captured["context"] = factory()

    monkeypatch.setattr("abhidharma.cli.play_live", fake_play_live)
    assert main(["--lang", "sin"]) == 0
    assert captured["language"] == "singlish"
    assert captured["color"] is True
    assert captured["theme"] == "ocean"
    assert captured["simulation"].object_name
    assert "Jeevitha udaharanaye citta-vithi ankaya: 1" in captured["context"]

def test_dashboard_option_nine_prints_ten_cli_examples(capsys, monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _prompt: "9")

    assert main(["--lang", "sin", "--no-color"]) == 0
    output = capsys.readouterr().out
    assert "CLI command udaharana 10k" in output
    assert output.count("abhidharma ") == 10
    assert 'abhidharma simulate profile --name "Demo User"' in output
    assert "abhidharma simulate live --lang sin" in output
    assert "abhidharma explain vithi" in output

    assert main(["--no-color"]) == 0
    output = capsys.readouterr().out
    assert "10 example CLI commands" in output
    assert "1. Eye-door process" in output
    assert "10. Explain the model" in output

def test_cli_examples_wrap_to_narrow_terminal(monkeypatch):
    monkeypatch.setattr(
        "abhidharma.cli.shutil.get_terminal_size",
        lambda fallback: os.terminal_size((40, 24)),
    )
    assert max(map(len, _cli_examples("en").splitlines())) <= 40

def test_dashboard_option_ten_displays_accuracy_warning_and_sources(capsys, monkeypatch):
    choices = iter(["10", "10"])
    monkeypatch.setattr("builtins.input", lambda _prompt: next(choices))

    assert main([]) == 0
    english = capsys.readouterr().out
    assert "Accuracy and primary Dhamma sources" in english
    assert "may contain errors or omissions" in english
    assert "original Theravāda Pāli Tipiṭaka" in english
    assert "https://www.tipitaka.org/" in english
    assert "https://suttacentral.net/" in english

    assert main(["--lang", "sin"]) == 0
    singlish = capsys.readouterr().out
    assert "Niwaradi bawa saha moola dharma srotas" in singlish
    assert "waradi ho apoorna wenna puluwan" in singlish
    assert "https://www.tipitaka.org/" in singlish
    assert "https://suttacentral.net/" in singlish

def test_dashboard_opens_website_and_reports_browser_failure(capsys, monkeypatch):
    from abhidharma.cli import WEBSITE_URL

    opened = []
    monkeypatch.setattr("builtins.input", lambda _prompt: "7")
    monkeypatch.setattr(
        "abhidharma.cli.webbrowser.open",
        lambda url: opened.append(url) or True,
    )
    assert main([]) == 0
    assert opened == [WEBSITE_URL]
    assert WEBSITE_URL in capsys.readouterr().out

    monkeypatch.setattr("abhidharma.cli.webbrowser.open", lambda _url: False)
    assert main(["--lang", "sin"]) == 1
    output = capsys.readouterr().out
    assert "Browser eka open karanna bari una" in output
    assert WEBSITE_URL in output

def test_javana_expand_explains_every_moment(capsys):
    main(["javan","--expand","--lang","en"])
    output=capsys.readouterr().out
    assert "Javana moment explanations (English)" in output
    assert all(f"{index}/7:" in output for index in range(1,8))
    assert "not seven different kinds of citta" in output
    assert "Object: selected object (illustrative mind-door process)" in output
    assert "First javana: its kamma may yield a result in this life (diṭṭhadhamma-vedanīya)" in output
    assert "Javanas 2–6:" in output
    assert "Seventh javana: its kamma may yield a result in the next life (upapajja-vedanīya)" in output
    assert "within a mind-door or five-door citta-vīthi" in output

    main(["javan","--expand","--lang","sin"])
    output=capsys.readouterr().out
    assert "Javana chiththa 7" in output
    assert "Aramuna: thoragath aramuna (manodvara vithi udaharana)" in output
    assert "Dittha-dhamma-vedaniya" in output
    assert "Apara-pariyaya-vedaniya" in output
    assert "Upapajja-vedaniya" in output
    assert "Me javana avastha manodvara ho panchadvara citta-vithiyak athule sidu we" in output

def test_animation_keyboard_interrupt_is_handled(monkeypatch):
    def interrupt(_delay):
        raise KeyboardInterrupt

    monkeypatch.setattr("abhidharma.animation.terminal.time.sleep", interrupt)
    output=StringIO()
    play(simulate_javana(), stream=output)
    assert "Animation interrupted." in output.getvalue()

def test_live_factory_randomizes_start_target_and_localizes_object(monkeypatch):
    monkeypatch.setattr("abhidharma.cli.random.choice", lambda values: values[0])
    sim, context = _live_simulation_factory("singlish")()
    assert sim.object_name == "penena rupa"
    assert context[1] == "Arambhaka dwaraya: random lesa thoragath chakkhu dwaraya"
    assert context[2] == "Ilangata target dwaraya: random lesa thoragath chakkhu dwaraya"

def test_live_cli_passes_duration_refresh_speed_and_language(monkeypatch):
    captured = {}

    def fake_play_live(factory, **options):
        captured.update(options)
        captured["simulation"], captured["context"] = factory()

    monkeypatch.setattr("abhidharma.cli.random.choice", lambda values: values[-1])
    monkeypatch.setattr("abhidharma.cli.play_live", fake_play_live)
    assert main([
        "simulate", "live", "--duration", "3", "--refresh-ms", "32",
        "--motion-speed", "2", "--lang", "s", "--theme", "ocean",
    ]) == 0
    assert captured["duration"] == 3
    assert captured["refresh_ms"] == 32
    assert captured["motion_speed"] == 2
    assert captured["language"] == "singlish"
    assert captured["color"] is True
    assert captured["theme"] == "ocean"
    assert captured["simulation"].door == "mano / mind"

def test_live_cli_defaults_to_ocean_colors(monkeypatch):
    captured = {}
    monkeypatch.setattr(
        "abhidharma.cli.play_live",
        lambda _factory, **options: captured.update(options),
    )
    assert main(["simulate", "live", "--duration", "1"]) == 0
    assert captured["color"] is True
    assert captured["theme"] == "ocean"
    assert captured["refresh_ms"] == 16

def test_live_animation_refreshes_and_finishes():
    output = StringIO()
    play_live(
        lambda: (simulate_eye_vithi(), ["Random starting door: eye door"]),
        duration=0.02,
        refresh_ms=16,
        motion_speed=10,
        stream=output,
    )
    displayed = output.getvalue()
    assert "Refresh: 16 ms" in displayed
    assert "Motion speed: 10x" in displayed
    assert "Duration reached" in displayed

def test_live_animation_reports_refresh_limited_motion_speed():
    output = StringIO()
    play_live(
        lambda: (simulate_eye_vithi(), []),
        duration=0.02,
        refresh_ms=50,
        motion_speed=1000.5,
        stream=output,
    )
    assert "Motion speed: 1000.5x | displayed: 9.0x" in output.getvalue()

def test_cli_accepts_extreme_motion_speed_with_default_ocean_theme(monkeypatch):
    captured = {}
    monkeypatch.setattr(
        "abhidharma.cli.play_live",
        lambda _factory, **options: captured.update(options),
    )
    main([
        "simulate", "live",
        "--motion-speed", "10000000000000000000000000000000000000.5",
        "--color",
    ])
    assert captured["motion_speed"] == 1e37
    assert captured["color"] is True
    assert captured["theme"] == "ocean"

def test_live_animation_stops_cleanly_on_keyboard_interrupt(monkeypatch):
    def interrupt(_delay):
        raise KeyboardInterrupt

    monkeypatch.setattr("abhidharma.animation.terminal.time.sleep", interrupt)
    output = StringIO()
    play_live(lambda: (simulate_eye_vithi(), []), stream=output)
    assert "Live simulation stopped." in output.getvalue()
    assert "Past life-continuum" in output.getvalue()

def test_planes_catalogue_has_all_31_bilingual_entries():
    assert len(PLANES)==31
    assert [plane.number for plane in PLANES]==list(range(1,32))
    assert all(plane.pali and plane.english and plane.singlish for plane in PLANES)
    assert [sum(plane.group==group for plane in PLANES)
            for group in ("apaya","kama_sugati","rupa","arupa")]==[4,7,16,4]

def test_planes_command_lists_both_languages(capsys):
    main(["planes"])
    output=capsys.readouterr().out
    assert output.count("English:")==31
    assert output.count("Singlish:")==31

def test_rebirth_simulation_uses_selected_plane_and_explains(capsys):
    sim=simulate_rebirth(9)
    assert [moment.name for moment in sim.moments]==[
        "cuti-citta","paṭisandhi-citta","bhavaṅga",
    ]
    assert "Contented deva realm" in sim.moments[1].english
    assert "Thusitha" in sim.moments[1].singlish

    main(["--plain","simulate","rebirth","--to","9","--lang","singlish"])
    output=capsys.readouterr().out
    assert "Patisandhi chiththaya" in output
    assert "Explanation (English):" in output
    assert "Vivaranaya (Singlish):" in output
    assert "not calculate kamma" in output

def test_rebirth_expand_prints_bilingual_plane_details(capsys):
    main(["--plain","simulate","rebirth","--to","28","--lang","sin","--expand"])
    output=capsys.readouterr().out
    assert "7  Bhavaṅga" in output
    assert "2 preceding and 2 later" in output
    assert "Expanded explanation (English)" in output
    assert "Vistarathmaka vivaranaya (Singlish)" in output
    assert "Ākāsānañcāyatana" in output
    assert "Aakaasaananchayathana" in output
    assert "Immaterial realms" in output

def test_long_singlish_moment_label_is_not_truncated():
    sim=simulate_rebirth(28,expand=True)
    assert len(sim.moments)==7
    assert all(moment.name=="bhavaṅga" for moment in sim.moments[:2])
    assert sim.moments[0].english.endswith("1/2")
    assert sim.moments[1].singlish.startswith("Pera bhawanga chiththaya 2/2")
    assert [moment.name for moment in sim.moments[2:5]]==[
        "cuti-citta","paṭisandhi-citta","bhavaṅga",
    ]
    assert all(moment.name=="bhavaṅga" for moment in sim.moments[5:])
    assert sim.moments[5].english.startswith("Illustrative later bhavaṅga moment 1/2")
    frame=_plain_frame(sim, 3, "singlish")
    assert "Aakaasaananchayathana" in frame
    assert "bhawaya" in frame

def test_rebirth_expand_allows_up_to_ten_context_moments():
    assert len(simulate_rebirth(28,expand=True,context_moments=10).moments)==23
    with pytest.raises(ValueError):
        simulate_rebirth(28,expand=True,context_moments=11)

def test_rebirth_without_destination_lists_planes_and_prompts(capsys, monkeypatch):
    prompts=[]
    monkeypatch.setattr("builtins.input", lambda prompt: prompts.append(prompt) or "9")
    assert main(["--plain","simulate","rebirth"])==0
    output=capsys.readouterr().out
    assert prompts==["\nSelect destination number (1-31) > "]
    assert "01. Niraya | English: Hell realm | Singlish: Niraya" in output
    assert "31. Nevasaññānāsaññāyatana" in output
    assert "Contented deva realm" in output

def test_rebirth_without_destination_handles_noninteractive_input(capsys, monkeypatch):
    def no_input(_prompt):
        raise EOFError

    monkeypatch.setattr("builtins.input", no_input)
    assert main(["simulate","rebirth"])==2
    assert "use --to 1-31" in capsys.readouterr().err

@pytest.mark.parametrize(
    ("language", "expected"),
    [("sin", "Patisandhi chiththaya"), ("s", "Patisandhi chiththaya"),
     ("e", "Rebirth-linking consciousness")],
)
def test_rebirth_language_shortcuts(capsys, language, expected):
    main(["--plain","simulate","rebirth","--to","9","--lang",language])
    assert expected in capsys.readouterr().out
