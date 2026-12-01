from functools import lru_cache

from ..citta.classifications import classify_javana
from ..simulation.models import Moment, VithiSimulation

@lru_cache(maxsize=1)
def _terms():
    from importlib.resources import files
    import json
    return json.loads(files("abhidharma.data").joinpath("terms.json").read_text(encoding="utf-8"))

def _moment(i, key, obj, function, category="process", note=""):
    data = _terms()
    pali, english, singlish, _ = data["moments"][key]
    return Moment(i, key, pali, english, singlish, function, obj, category, note)

def _validate(kind, feeling):
    roots = {"kusala": "alobha", "akusala": "lobha", "kiriya": "alobha"}
    if kind not in roots:
        raise ValueError(f"javana kind must be one of {tuple(roots)}")
    classify_javana(kind, roots[kind], feeling)

SENSE_DOORS = {
    "eye": ("cakkhuviññāṇa", "Pañcadvāra Cakkhu-vīthi (teaching pattern)", "cakkhu / eye", "Chakkhu dwaraya"),
    "ear": ("sotaviññāṇa", "Pañcadvāra Sota-vīthi (teaching pattern)", "sota / ear", "Sota dwaraya"),
    "nose": ("ghānaviññāṇa", "Pañcadvāra Ghāna-vīthi (teaching pattern)", "ghāna / nose", "Ghana dwaraya"),
    "tongue": ("jivhāviññāṇa", "Pañcadvāra Jivhā-vīthi (teaching pattern)", "jivhā / tongue", "Jivha dwaraya"),
    "body": ("kāyaviññāṇa", "Pañcadvāra Kāya-vīthi (teaching pattern)", "kāya / body", "Kaya dwaraya"),
}

def sense_door_vithi(door="eye", object_name=None, javana_kind="kusala", feeling="upekkha"):
    if door not in SENSE_DOORS:
        raise ValueError(f"door must be one of {tuple(SENSE_DOORS)}")
    _validate(javana_kind, feeling)
    consciousness_key, title, door_name, door_singlish = SENSE_DOORS[door]
    if object_name is None:
        object_name = {
            "eye": "visible form",
            "ear": "sound",
            "nose": "odour",
            "tongue": "flavour",
            "body": "tangible object",
        }[door]
    moments = []
    sequence = [
      ("atīta-bhavaṅga","Past bhavaṅga", "background"),
      ("bhavaṅga-calana","Vibration", "background"),
      ("bhavaṅgupaccheda","Arrest", "background"),
      ("pañcadvārāvajjana","Adverting","door"),
      (consciousness_key, "Sense consciousness", "sense"),
      ("sampaṭicchana","Receiving","cognitive"),
      ("santīraṇa","Investigating","cognitive"),
      ("votthapana","Determining","cognitive"),
    ]
    for key, fn, cat in sequence:
        moments.append(_moment(len(moments)+1,key,object_name,fn,cat))
    for n in range(1,8):
        moments.append(_moment(len(moments)+1,"javana",object_name,
            f"Javana {n}/7", "javana",
            f"{javana_kind.upper()} scenario; root/feeling supplied by caller ({feeling})"))
    for n in range(1,3):
        moments.append(_moment(len(moments)+1,"tadārammaṇa",object_name,
            f"Registration {n}/2","registration",
            "Included in this illustrative full-strength pattern; not universal"))
    moments.append(_moment(len(moments)+1,"bhavaṅga-return",object_name,
                            "Resume bhavaṅga","background"))
    return VithiSimulation(
      title, door_name, object_name, moments,
      [f"Illustrative full-strength {door} sense-door sequence based on Abhidharma Mārga.",
       "Seven javana moments and two registration moments are shown as the standard teaching pattern.",
       "Other object-strength classes and exceptions are not inferred by this simplified builder.",
       f"Javana class '{javana_kind}' and feeling '{feeling}' are scenario inputs, not a moral judgement."],
      title_singlish=f"Panchadwara {door_singlish.replace(' dwaraya', '')} citta-vithi (igena ganeeme udaharanaya)",
      door_singlish=door_singlish,
    )

def eye_door_vithi(object_name="visible form", javana_kind="kusala", feeling="upekkha"):
    return sense_door_vithi("eye", object_name, javana_kind, feeling)

def mind_door_vithi(object_name="mental object", javana_kind="kusala", feeling="upekkha"):
    _validate(javana_kind, feeling)
    moments = [_moment(1,"manodvārāvajjana",object_name,"Mind-door adverting","door")]
    for n in range(1,8):
        moments.append(_moment(len(moments)+1,"javana",object_name,
            f"Javana {n}/7","javana",
            f"{javana_kind.upper()} scenario; feeling={feeling}"))
    moments.append(_moment(len(moments)+1,"bhavaṅga-return",object_name,
                            "Resume bhavaṅga","background"))
    return VithiSimulation(
      "Manodvāra-vīthi (compact teaching pattern)", "mano / mind", object_name, moments,
      ["Compact mind-door template for learning; not a complete implementation of all nine patterns.",
       "The mental object may be a present, past, future, or conceptual object according to the teaching context.",
       "Javana class and feeling are explicit scenario parameters."],
      title_singlish="Manodwara citta-vithi (compact igena ganeeme udaharanaya)",
      door_singlish="Mano dwaraya",
    )
