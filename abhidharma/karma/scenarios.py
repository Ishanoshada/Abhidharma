from .classification import classify_kamma

def kamma_scenario(ethical_kind="kusala", function="janaka", result_order="garuka", result_time="ditthadhamma"):
    c = classify_kamma(ethical_kind,function,result_order,result_time)
    return {
      "title": "Kamma classification scenario",
      "ethical_kind": c.ethical_kind,
      "function": {"key":c.function_key,"pali":c.function_pali,"english":c.function_english,"singlish":c.function_singlish},
      "result_order": {"key":c.order_key,"pali":c.order_pali,"english":c.order_english,"singlish":c.order_singlish},
      "result_time": {"key":c.time_key,"pali":c.time_pali,"english":c.time_english,"singlish":c.time_singlish},
      "warning": "Classification demonstration only. No personal karmic result, rebirth, lifespan, or future event is predicted."
    }
