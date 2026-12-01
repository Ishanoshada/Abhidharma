from abhidharma import classify_kamma

classification = classify_kamma(
    ethical_kind="kusala",
    function="janaka",
    result_order="garuka",
    result_time="upapajja",
)
for key, value in classification.__dict__.items():
    print(f"{key}: {value}")
