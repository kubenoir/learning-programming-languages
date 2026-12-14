"""03. lépés: PyTorch-alapok. Tenzor, automatikus deriválás, nn.Module, optimalizáló, DataLoader, mentés.
Ugyanaz a félhold-feladat, mint a 02. lépésben, de most a PyTorch végzi a visszaterjesztést."""
import time

import torch
from sklearn.datasets import make_moons
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

torch.manual_seed(0)

# 1. Tenzor: a NumPy-tömb PyTorch-megfelelője, amely GPU-n is élhet és deriválni is tud
a = torch.tensor([[1.0, 2.0], [3.0, 4.0]])
print("Tenzor:", a.tolist(), "alak:", tuple(a.shape), "típus:", a.dtype)
print("Mátrixszorzás a @ a:", (a @ a).tolist())

# 2. Automatikus deriválás: a PyTorch megjegyzi a műveleteket, és a backward() kiszámolja a deriváltakat.
#    Ellenőrzés: f(w) = (3w − 6)² deriváltja kézzel 2·(3w − 6)·3, w=4-nél 36.
w = torch.tensor(4.0, requires_grad=True)
f = (3 * w - 6) ** 2
f.backward()
print(f"Automatikus derivált: {w.grad.item()}, kézzel: {2 * (3 * 4 - 6) * 3}")

# 3. Ugyanaz a háló, mint a 02. lépésben, nn.Module-ként. A visszaterjesztést nem kell megírni.
X, y = make_moons(n_samples=600, noise=0.25, random_state=0)
X, y = torch.tensor(X, dtype=torch.float32), torch.tensor(y, dtype=torch.float32).unsqueeze(1)
X_tan, y_tan, X_teszt, y_teszt = X[:400], y[:400], X[400:], y[400:]


class Halo(nn.Module):
    def __init__(self, rejtett=16):
        super().__init__()
        self.retegek = nn.Sequential(nn.Linear(2, rejtett), nn.Tanh(), nn.Linear(rejtett, 1))

    def forward(self, x):
        return self.retegek(x)          # nyers pontszám (logit); a szigmoidot a veszteség tartalmazza


# 4. Eszköz: NVIDIA GPU (cuda), Apple GPU (mps) vagy processzor. Ekkora feladatnál a CPU a leggyorsabb.
eszkoz = "cpu"
modell = Halo().to(eszkoz)
print(f"Paraméterek száma: {sum(p.numel() for p in modell.parameters())}")

# 5. DataLoader: kis kötegekben (mini-batch), minden korszakban újrakeverve adja az adatot
betolto = DataLoader(TensorDataset(X_tan, y_tan), batch_size=32, shuffle=True)
veszteseg_fv = nn.BCEWithLogitsLoss()          # szigmoid + bináris keresztentrópia, numerikusan stabilan
optimalizalo = torch.optim.Adam(modell.parameters(), lr=0.01)


def pontossag(X, y):
    modell.eval()
    with torch.no_grad():                       # kiértékeléskor nem kell deriválás: gyorsabb, kevesebb memória
        return ((modell(X.to(eszkoz)) > 0).float().cpu() == y).float().mean().item()


# 6. A tanítóciklus: ez a minta minden PyTorch-tanításban ugyanaz
t0 = time.perf_counter()
for korszak in range(1, 101):
    modell.train()
    for xb, yb in betolto:
        xb, yb = xb.to(eszkoz), yb.to(eszkoz)
        veszteseg = veszteseg_fv(modell(xb), yb)   # előreterjesztés és veszteség
        optimalizalo.zero_grad()                   # az előző köteg gradienseinek törlése
        veszteseg.backward()                       # visszaterjesztés: minden paraméter .grad mezője kitöltődik
        optimalizalo.step()                        # paraméterfrissítés
    if korszak in (1, 10, 50, 100):
        print(f"korszak {korszak:>3}: utolsó köteg vesztesége {veszteseg.item():.3f}, "
              f"teszt pontosság {pontossag(X_teszt, y_teszt):.3f}")
print(f"Tanítás: {time.perf_counter() - t0:.1f} s")

# 7. Mentés és visszatöltés: a súlyokat (state_dict) mentjük, nem a teljes objektumot
torch.save(modell.state_dict(), "halo.pt")
uj = Halo()
uj.load_state_dict(torch.load("halo.pt"))
uj.eval()
with torch.no_grad():
    egyezik = torch.equal(uj(X_teszt) > 0, modell(X_teszt) > 0)
print(f"Visszatöltött modell ugyanazt jósolja: {egyezik}")
