from ..citta.classifications import classify_javana
from ..simulation.models import Moment, VithiSimulation

def build_javana(
    kind="kusala",
    root="alobha",
    feeling="upekkha",
    object_name="selected object (illustrative mind-door process)",
):
    c = classify_javana(kind, root, feeling)
    moments = [
      Moment(i, "javana", "Javana", c.english, c.singlish,
             f"Impulsion {i}/7", object_name, "javana",
             f"class={kind}; roots={','.join(c.roots) or 'unspecified'}; feeling={feeling}")
      for i in range(1,8)
    ]
    return VithiSimulation(
      "Seven javana moments",
      "within an illustrative mind-door citta-vīthi",
      object_name,
      moments,
      [
        "This illustration shows seven javana moments in a mind-door citta-vīthi; javana also occurs in five-door processes.",
        "Result-time categories describe when kamma may bear fruit; they do not guarantee a result.",
        "This is a teaching sequence, not a measurement of milliseconds or brain activity."
      ],
      title_singlish="Javana chiththa 7",
      door_singlish="manodvaraya citta-vithi udaharanayak athule",
      object_name_singlish="thoragath aramuna (manodvara vithi udaharana)",
      assumptions_singlish=[
        "Me udaharanaya manodvara citta-vithiyak athule javana avastha hathak penwanawa; javana panchadvara vithi walath sidu wenawa.",
        "Vipaka kaalaya anuwa kamma wargikaranaya karanne vipaka labiya haki kaalaya; vipakaya aniwaryayak nowe.",
        "Me igena ganeeme piliwelak misak milliseconds ho brain kriyawa maap kirimak nowe."
      ]
    )
