"""15. lépés: böngészős demó Gradióval, a 10. lépés HTTP-szolgáltatására építve.
A demó nem tölt be modellt: a feltöltött képet továbbküldi a /predict végpontnak, és a választ jeleníti meg.
Így a demó és minden más kliens ugyanazt a modellt, ugyanazt az előfeldolgozást és ugyanazt az ellenőrzést használja.
Indítás: előbb a szolgáltatás (10. lépés, 8000-es port), utána: python demo.py  → http://127.0.0.1:7860"""
import io
import os

os.environ.setdefault("GRADIO_ANALYTICS_ENABLED", "False")     # a Gradio alapból használati statisztikát küldene

import gradio as gr  # noqa: E402
import httpx  # noqa: E402
from PIL import Image  # noqa: E402

API = os.environ.get("BAB_API", "http://127.0.0.1:8000")
MAGYAR = {"angular_leaf_spot": "szögletes levélfoltosság", "bean_rust": "babrozsda", "healthy": "egészséges"}
KUSZOB = 0.7        # a 07. lépés magabiztossági küszöbe: alatta emberi ellenőrzést kérünk


def felismer(kep: Image.Image):
    if kep is None:
        raise gr.Error("Tölts fel egy képet.")
    puffer = io.BytesIO()
    kep.convert("RGB").save(puffer, format="JPEG", quality=95)
    try:
        valasz = httpx.post(f"{API}/predict", files={"fajl": ("kep.jpg", puffer.getvalue(), "image/jpeg")}, timeout=30)
    except httpx.ConnectError:
        raise gr.Error(f"A szolgáltatás nem érhető el ({API}). Fut a 10. lépés uvicornja?")
    if valasz.status_code != 200:
        raise gr.Error(f"A szolgáltatás hibát adott ({valasz.status_code}): {valasz.json().get('detail')}")
    eredmeny = valasz.json()
    valoszinusegek = {MAGYAR[o]: p for o, p in eredmeny["valoszinusegek"].items()}
    legjobb = max(valoszinusegek.values())
    if legjobb < KUSZOB:
        uzenet = f"Bizonytalan ({legjobb:.0%}): ezt a képet érdemes szakértőnek is megnéznie."
    else:
        uzenet = f"A modell szerint: **{MAGYAR[eredmeny['osztaly']]}** ({legjobb:.0%})."
    return valoszinusegek, uzenet


with gr.Blocks(title="Babnövény-levél betegségfelismerő") as demo:
    gr.Markdown("# Babnövény-levél betegségfelismerő\nTölts fel egy fotót egy babnövény leveléről. "
                "A képet a 10. lépés HTTP-szolgáltatása értékeli ki.")
    with gr.Row():
        bemenet = gr.Image(type="pil", label="Levélfotó")
        with gr.Column():
            valoszinuseg = gr.Label(num_top_classes=3, label="Valószínűségek")
            szoveg = gr.Markdown()
    gomb = gr.Button("Felismerés", variant="primary")
    gomb.click(felismer, inputs=bemenet, outputs=[valoszinuseg, szoveg])
    gr.Examples(examples=["peldak/egeszseges.jpg", "peldak/babrozsda.jpg", "peldak/foltossag.jpg"],
                inputs=bemenet)

if __name__ == "__main__":
    # Csak a saját gépről érhető el; share=True nyilvános linket adna a Gradio szerverein át
    demo.launch(server_name="127.0.0.1", server_port=7860)
