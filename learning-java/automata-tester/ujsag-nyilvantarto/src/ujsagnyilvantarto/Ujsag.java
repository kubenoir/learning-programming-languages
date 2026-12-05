package ujsagnyilvantarto;

public class Ujsag {
    private String nev;
    private String kiado;
    private int ar;

    public Ujsag(String nev, String kiado, int ar) {
        setNev(nev);
        setKiado(kiado);
        setAr(ar);
    }

    public String getNev() {
        return nev;
    }

    public void setNev(String nev) {
        if (nev == null || nev.trim().isEmpty()) {
            throw new IllegalArgumentException("A megnevezés nem lehet üres!");
        }
        this.nev = nev;
    }

    public String getKiado() {
        return kiado;
    }

    public void setKiado(String kiado) {
        if (kiado == null || kiado.trim().isEmpty()) {
            throw new IllegalArgumentException("A kiadó nem lehet üres!");
        }
        this.kiado = kiado;
    }

    public int getAr() {
        return ar;
    }

    public void setAr(int ar) {
        if (ar < 0) {
            throw new IllegalArgumentException("Az ár nem lehet negatív!");
        }
        this.ar = ar;
    }

    public final double afaTartalomSzamit() {
        return this.ar * 0.05;
    }

    public final int hetiArkalkulacio() {
        return ar * hetiSzorzo();
    }

    protected int hetiSzorzo() {
        return 1;
    }
}
