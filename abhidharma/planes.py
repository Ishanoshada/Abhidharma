from dataclasses import dataclass


@dataclass(frozen=True)
class PlaneOfExistence:
    number: int
    key: str
    pali: str
    english: str
    singlish: str
    group: str


PLANE_GROUPS = {
    "apaya": ("Lower realms (apāya)", "Apaya thala"),
    "kama_sugati": ("Sense-sphere fortunate realms", "Kama sugathi thala"),
    "rupa": ("Fine-material realms (rūpa-loka)", "Rupa loka"),
    "arupa": ("Immaterial realms (arūpa-loka)", "Arupa loka"),
}

PLANES = (
    PlaneOfExistence(1, "niraya", "Niraya", "Hell realm", "Niraya", "apaya"),
    PlaneOfExistence(2, "tiracchana-yoni", "Tiracchāna-yoni", "Animal realm", "Thirachchana yoni", "apaya"),
    PlaneOfExistence(3, "peta", "Peta", "Hungry-ghost realm", "Petha", "apaya"),
    PlaneOfExistence(4, "asura", "Asura", "Asura realm", "Asura", "apaya"),
    PlaneOfExistence(5, "manussa", "Manussa", "Human realm", "Manussa", "kama_sugati"),
    PlaneOfExistence(6, "catumaharajika", "Cātummahārājika", "Realm of the Four Great Kings", "Chaathummahaaraajika", "kama_sugati"),
    PlaneOfExistence(7, "tavatimsa", "Tāvatiṃsa", "Realm of the Thirty-three", "Thaawathinsa", "kama_sugati"),
    PlaneOfExistence(8, "yama", "Yāma", "Yāma deva realm", "Yaama", "kama_sugati"),
    PlaneOfExistence(9, "tusita", "Tusita", "Contented deva realm", "Thusitha", "kama_sugati"),
    PlaneOfExistence(10, "nimmanarati", "Nimmānarati", "Devas delighting in creation", "Nimmaanarathi", "kama_sugati"),
    PlaneOfExistence(11, "paranimmitavasavatti", "Paranimmitavasavatti", "Devas controlling others' creations", "Paranimmitawasawaththi", "kama_sugati"),
    PlaneOfExistence(12, "brahma-parisajja", "Brahma-pārisajja", "Brahmā's retinue", "Brahma paarisajja", "rupa"),
    PlaneOfExistence(13, "brahma-purohita", "Brahma-purohita", "Brahmā's ministers", "Brahma purohitha", "rupa"),
    PlaneOfExistence(14, "maha-brahma", "Mahā-brahmā", "Great Brahmā realm", "Maha brahma", "rupa"),
    PlaneOfExistence(15, "parittabha", "Parittābha", "Realm of Minor Radiance", "Pariththabha", "rupa"),
    PlaneOfExistence(16, "appamanabha", "Appamāṇābha", "Realm of Infinite Radiance", "Appamaanaabha", "rupa"),
    PlaneOfExistence(17, "abhassara", "Ābhassara", "Realm of Streaming Radiance", "Aabhassara", "rupa"),
    PlaneOfExistence(18, "parittasubha", "Parittasubha", "Realm of Minor Aura", "Pariththasubha", "rupa"),
    PlaneOfExistence(19, "appamanasubha", "Appamāṇasubha", "Realm of Infinite Aura", "Appamaana subha", "rupa"),
    PlaneOfExistence(20, "subhakinna", "Subhakiṇṇa", "Realm of Refulgent Glory", "Subhakinna", "rupa"),
    PlaneOfExistence(21, "vehapphala", "Vehapphala", "Realm of Great Fruit", "Wehapphala", "rupa"),
    PlaneOfExistence(22, "asannasatta", "Asaññasatta", "Realm of non-percipient beings", "Asannasaththa", "rupa"),
    PlaneOfExistence(23, "aviha", "Avihā", "The Stable Pure Abode", "Aviha", "rupa"),
    PlaneOfExistence(24, "atappa", "Atappā", "The Untroubled Pure Abode", "Athappa", "rupa"),
    PlaneOfExistence(25, "sudassa", "Sudassā", "The Beautiful Pure Abode", "Sudassa", "rupa"),
    PlaneOfExistence(26, "sudassi", "Sudassī", "The Clear-sighted Pure Abode", "Sudassi", "rupa"),
    PlaneOfExistence(27, "akanittha", "Akanittha", "The Highest Pure Abode", "Akanittha", "rupa"),
    PlaneOfExistence(28, "akasanancayatana", "Ākāsānañcāyatana", "Base of Infinite Space", "Aakaasaananchayathana", "arupa"),
    PlaneOfExistence(29, "vinnanancayatana", "Viññāṇañcāyatana", "Base of Infinite Consciousness", "Vinnaananchayathana", "arupa"),
    PlaneOfExistence(30, "akincannayatana", "Ākiñcaññāyatana", "Base of Nothingness", "Aakinchanchayathana", "arupa"),
    PlaneOfExistence(31, "nevasaññanasaññayatana", "Nevasaññānāsaññāyatana", "Base of Neither Perception Nor Non-perception", "Nevasannaanasannayathana", "arupa"),
)

PLANES_BY_NUMBER = {plane.number: plane for plane in PLANES}


def get_plane(number):
    if isinstance(number, bool) or not isinstance(number, int) or number not in PLANES_BY_NUMBER:
        raise ValueError("plane number must be an integer from 1 to 31")
    return PLANES_BY_NUMBER[number]
