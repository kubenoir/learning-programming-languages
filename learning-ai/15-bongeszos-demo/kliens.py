"""A demó programból is hívható: a Gradio minden felülethez API-t is ad (a lap alján: „Use via API”).
Futtatás (a szolgáltatás és a demó fusson): python kliens.py kep1.jpg kep2.jpg ..."""
import os
import sys

os.environ.setdefault("GRADIO_ANALYTICS_ENABLED", "False")

from gradio_client import Client, handle_file  # noqa: E402

kliens = Client("http://127.0.0.1:7860/", verbose=False)
for utvonal in sys.argv[1:]:
    try:
        cimke, szoveg = kliens.predict(handle_file(utvonal), api_name="/felismer")
    except Exception as hiba:                 # a demó gr.Error-ja a kliensen kivételként jelenik meg
        print(f"{os.path.basename(utvonal):<16} hiba: {hiba}")
        continue
    valoszinusegek = ", ".join(f"{c['label']} {c['confidence']:.3f}" for c in cimke["confidences"])
    print(f"{os.path.basename(utvonal):<16} {valoszinusegek}\n{'':<16} {szoveg}")
