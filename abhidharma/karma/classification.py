from dataclasses import dataclass

FUNCTIONS = {
 "janaka": ("Janaka-kamma","Generating kamma","Janaka kamma — vipaka saha rupa upadana karana"),
 "upatthambhaka": ("Upatthambhaka-kamma","Supporting kamma","Upatthambhaka kamma — jeevithaya pawathwimata udaw karana"),
 "upapilaka": ("Upapīḷaka-kamma","Obstructing / afflicting kamma","Upapilaka kamma — anith karma vipaka walata badha karana"),
 "upaghataka": ("Upaghātaka-kamma","Destructive / cutting-off kamma","Upaghataka kamma — anith karma balaya binndana"),
}
ORDERS = {
 "garuka": ("Garuka-kamma","Weighty kamma","Garuka kamma — balawath kamma"),
 "asanna": ("Āsanna-kamma","Proximate / near-death kamma","Asanna kamma — maranaasanna awasthaawe mathak wena saha siduwana kamma"),
 "acinna": ("Āciṇṇa-kamma","Habitually performed kamma","Aachinna kamma — puruddata karana kamma"),
 "katatta": ("Katattā-kamma","Other / accumulated kamma","Katatta kamma — ithiri kala kamma"),
}
TIMES = {
 "ditthadhamma": ("Diṭṭhadhammavedanīya","Result in this life","Me bhawayedi vipaka dena kamma"),
 "upapajja": ("Upapajjavedanīya","Result in the next life","Ilangha bhawayedi vipaka dena kamma"),
 "aparapariya": ("Aparāpariyavedanīya","Result in a later life","Pasu bhawa waladi vipaka dena kamma"),
 "ahosi": ("Ahosi-kamma","Kamma that has become ineffective for giving its result","Vipaka deemata shakthiya nathi wu kamma"),
}
@dataclass(frozen=True)
class KammaClassification:
    ethical_kind: str
    function_key: str
    function_pali: str
    function_english: str
    function_singlish: str
    order_key: str
    order_pali: str
    order_english: str
    order_singlish: str
    time_key: str
    time_pali: str
    time_english: str
    time_singlish: str

def classify_kamma(ethical_kind="kusala", function="janaka", result_order="garuka", result_time="ditthadhamma"):
    if ethical_kind not in {"kusala","akusala"}:
        raise ValueError("ethical_kind must be kusala or akusala")
    if function not in FUNCTIONS: raise ValueError(f"function must be one of {tuple(FUNCTIONS)}")
    if result_order not in ORDERS: raise ValueError(f"result_order must be one of {tuple(ORDERS)}")
    if result_time not in TIMES: raise ValueError(f"result_time must be one of {tuple(TIMES)}")
    fp,fe,fs=FUNCTIONS[function]; op,oe,os=ORDERS[result_order]; tp,te,ts=TIMES[result_time]
    return KammaClassification(ethical_kind,function,fp,fe,fs,result_order,op,oe,os,result_time,tp,te,ts)
