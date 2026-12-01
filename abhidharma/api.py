from dataclasses import replace
from .chiththa_vithi.builders import eye_door_vithi, mind_door_vithi, sense_door_vithi
from .javan.engine import build_javana
from .karma.classification import classify_kamma as _classify_kamma
from .karma.scenarios import kamma_scenario
from .planes import get_plane
from .simulation.models import Moment, VithiSimulation

def simulate_eye_vithi(object_name="visible form", javana="kusala", feeling="upekkha"):
    return eye_door_vithi(object_name=object_name, javana_kind=javana, feeling=feeling)

def simulate_sense_door_vithi(door="eye", object_name=None, javana="kusala", feeling="upekkha"):
    return sense_door_vithi(
        door=door, object_name=object_name, javana_kind=javana, feeling=feeling
    )

def simulate_mind_door_vithi(object_name="mental object", javana="kusala", feeling="upekkha"):
    return mind_door_vithi(object_name=object_name, javana_kind=javana, feeling=feeling)

def simulate_javana(kind="kusala", root="alobha", feeling="upekkha"):
    return build_javana(kind=kind, root=root, feeling=feeling)

def classify_kamma(kind="kusala", function="janaka", result_order="garuka", result_time="ditthadhamma"):
    return _classify_kamma(kind, function, result_order, result_time)

def simulate_kamma_scenario(kind="kusala", function="janaka", result_order="garuka", result_time="ditthadhamma"):
    return kamma_scenario(kind, function, result_order, result_time)

def simulate_rebirth(destination, expand=False, context_moments=2):
    plane = get_plane(destination)
    if isinstance(context_moments, bool) or not isinstance(context_moments, int) or not 1 <= context_moments <= 10:
        raise ValueError("context_moments must be an integer from 1 to 10")
    moments = [
        Moment(
            1, "cuti-citta", "Cuti-citta",
            "Death consciousness ends the previous existence",
            "Chuthi chiththaya — peradiga bhawaya awasan weema",
            "Death-consciousness", "previous existence", "death",
        ),
        Moment(
            2, "paṭisandhi-citta", "Paṭisandhi-citta",
            f"Rebirth-linking consciousness in {plane.english}",
            f"Patisandhi chiththaya — {plane.singlish} bhawaya",
            "Rebirth-linking", plane.pali, "rebirth",
        ),
        Moment(
            3, "bhavaṅga", "Bhavaṅga",
            f"Life-continuum in {plane.english}",
            f"Bhawanga chiththaya — {plane.singlish} bhawaya",
            "Life-continuum", plane.pali, "rebirth",
        ),
    ]
    assumptions = [
        f"The destination, {plane.english}, is explicitly selected by the user for this illustration.",
        "This compact teaching sequence does not model the causes or conditions that determine an actual rebirth.",
    ]
    if expand:
        preceding = [
            Moment(
                index, "bhavaṅga", "Bhavaṅga",
                f"Illustrative preceding bhavaṅga moment {index}/{context_moments}",
                f"Pera bhawanga chiththaya {index}/{context_moments} (udaharanayak)",
                "Life-continuum context", "previous existence", "background",
                "Illustrative display context only; the count is not doctrinally fixed.",
            )
            for index in range(1, context_moments + 1)
        ]
        cuti = replace(moments[0], index=context_moments + 1)
        paṭisandhi = replace(moments[1], index=context_moments + 2)
        initial_bhavaṅga = replace(moments[2], index=context_moments + 3)
        following = [
            Moment(
                index + context_moments + 3, "bhavaṅga", "Bhavaṅga",
                f"Illustrative later bhavaṅga moment {index}/{context_moments} in {plane.english}",
                f"Pasuwana bhawanga chiththaya {index}/{context_moments} — {plane.singlish} bhawaya",
                "Life-continuum context", plane.pali, "background",
                "Illustrative display context only; the count is not doctrinally fixed.",
            )
            for index in range(1, context_moments + 1)
        ]
        moments = preceding + [cuti, paṭisandhi, initial_bhavaṅga] + following
        assumptions.append(
            f"The {context_moments} preceding and {context_moments} later bhavaṅga entries are illustrative display windows around the 3 core moments, not a fixed doctrinal count or measured sequence."
        )
    return VithiSimulation(
        f"Death-to-rebirth transition: {plane.english}",
        "death / rebirth",
        plane.english,
        moments,
        assumptions,
    )
