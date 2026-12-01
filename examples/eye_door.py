from abhidharma import simulate_eye_vithi
from abhidharma.animation import play, render

simulation = simulate_eye_vithi(
    object_name="a lotus seen at the pond",
    javana="kusala",
    feeling="somanassa",
)
print(render(simulation, language="singlish"))
play(simulation, speed=1.3)
