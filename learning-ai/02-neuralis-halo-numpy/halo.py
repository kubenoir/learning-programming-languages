"""02. lépés: kétrétegű neurális háló nulláról, NumPy-jal, kézzel írt visszaterjesztéssel.

Feladat: két egymásba fonódó „félhold” alakú pontfelhő szétválasztása (sklearn make_moons).
Egy egyenes ezt nem tudja jól, egy rejtett réteggel rendelkező háló igen."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from sklearn.datasets import make_moons  # noqa: E402

rng = np.random.default_rng(0)
X, y = make_moons(n_samples=600, noise=0.25, random_state=0)
y = y.reshape(-1, 1).astype(float)
X_tan, y_tan, X_teszt, y_teszt = X[:400], y[:400], X[400:], y[400:]


def szigmoid(z):
    return 1 / (1 + np.exp(-z))


def bce(p, y):
    """Bináris keresztentrópia: osztályozásnál ez a szokásos veszteség."""
    p = np.clip(p, 1e-7, 1 - 1e-7)
    return -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))


class Halo:
    """2 bemenet → REJTETT rejtett neuron (tanh) → 1 kimenet (szigmoid: valószínűség)."""

    def __init__(self, rejtett):
        # Kis véletlen kezdősúlyok. Ha mind 0 lenne, minden rejtett neuron ugyanazt tanulná.
        self.W1 = rng.normal(0, 1, (2, rejtett)) / np.sqrt(2)
        self.b1 = np.zeros(rejtett)
        self.W2 = rng.normal(0, 1, (rejtett, 1)) / np.sqrt(rejtett)
        self.b2 = np.zeros(1)

    def elore(self, X):
        """Előreterjesztés; a köztes értékeket elmentjük, mert a visszaterjesztés kéri őket."""
        self.X = X
        self.h = np.tanh(X @ self.W1 + self.b1)
        self.p = szigmoid(self.h @ self.W2 + self.b2)
        return self.p

    def vissza(self, y):
        """Visszaterjesztés: a láncszabály alkalmazása rétegről rétegre, hátulról előre."""
        n = len(y)
        d_z2 = (self.p - y) / n                       # szigmoid + BCE deriváltja együtt: p − y
        self.dW2 = self.h.T @ d_z2
        self.db2 = d_z2.sum(axis=0)
        d_h = d_z2 @ self.W2.T
        d_z1 = d_h * (1 - self.h ** 2)                # tanh deriváltja: 1 − tanh²
        self.dW1 = self.X.T @ d_z1
        self.db1 = d_z1.sum(axis=0)

    def parameterek(self):
        return [("W1", self.W1, "dW1"), ("b1", self.b1, "db1"), ("W2", self.W2, "dW2"), ("b2", self.b2, "db2")]


# 1. Gradiensellenőrzés: a kézzel számolt deriváltat összevetjük a numerikus közelítéssel.
#    Ha itt hiba van, a háló „tanul”, csak rosszul; ezért ezt mindig érdemes megnézni.
halo = Halo(rejtett=4)
halo.elore(X_tan[:20]); halo.vissza(y_tan[:20])
legnagyobb = 0.0
for nev, P, dnev in halo.parameterek():
    G = getattr(halo, dnev)
    for i in np.ndindex(P.shape):
        regi = P[i]
        P[i] = regi + 1e-5; plusz = bce(halo.elore(X_tan[:20]), y_tan[:20])
        P[i] = regi - 1e-5; minusz = bce(halo.elore(X_tan[:20]), y_tan[:20])
        P[i] = regi
        numerikus = (plusz - minusz) / 2e-5
        legnagyobb = max(legnagyobb, abs(numerikus - G[i]) / max(1e-8, abs(numerikus) + abs(G[i])))
print(f"Gradiensellenőrzés: legnagyobb relatív eltérés {legnagyobb:.1e} (1e-6 alatt jó)")


# 2. Tanítás: teljes kötegű gradiens-süllyedés
def tanit(rejtett, korszakok=3000, rata=0.5):
    h = Halo(rejtett)
    for k in range(korszakok):
        h.elore(X_tan)
        h.vissza(y_tan)
        for _, P, dnev in h.parameterek():
            P -= rata * getattr(h, dnev)
    return h


def pontossag(h, X, y):
    return np.mean((h.elore(X) > 0.5) == y)


# Összevetés: logisztikus regresszió (rejtett réteg nélkül) = egyenes döntési határ
w = np.zeros((2, 1)); b = 0.0
for _ in range(3000):
    p = szigmoid(X_tan @ w + b)
    w -= 0.5 * X_tan.T @ (p - y_tan) / len(y_tan)
    b -= 0.5 * np.mean(p - y_tan)
print(f"Logisztikus regresszió (egyenes határ): teszt pontosság {np.mean((szigmoid(X_teszt @ w + b) > 0.5) == y_teszt):.3f}")

halok = {}
for rejtett in (2, 4, 16):
    halok[rejtett] = tanit(rejtett)
    print(f"Neurális háló, {rejtett:>2} rejtett neuron: tanító pontosság {pontossag(halok[rejtett], X_tan, y_tan):.3f}, "
          f"teszt pontosság {pontossag(halok[rejtett], X_teszt, y_teszt):.3f}, "
          f"veszteség {bce(halok[rejtett].elore(X_tan), y_tan):.3f}")

# 3. A döntési határ kirajzolása
xx, yy = np.meshgrid(np.linspace(-2, 3, 300), np.linspace(-1.5, 2, 300))
racs = np.c_[xx.ravel(), yy.ravel()]
abra, tengelyek = plt.subplots(1, 2, figsize=(10, 4))
for t, (cim, p) in zip(tengelyek, [("Logisztikus regresszió", szigmoid(racs @ w + b)),
                                   ("Neurális háló, 16 rejtett neuron", halok[16].elore(racs))]):
    t.contourf(xx, yy, p.reshape(xx.shape), levels=20, cmap="RdBu", alpha=0.6)
    t.scatter(X_teszt[:, 0], X_teszt[:, 1], c=y_teszt.ravel(), cmap="RdBu", edgecolors="k", s=18)
    t.set_title(cim)
abra.tight_layout()
abra.savefig("dontesi_hatar.png", dpi=80)
print("Ábra mentve: dontesi_hatar.png")
