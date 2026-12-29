package ujsagnyilvantarto;

public class Napilap extends Ujsag {
    private int hetiMegjelenesSzam;

    public Napilap(String nev, String kiado, int ar, int hetiMegjelenesSzam) {
        super(nev, kiado, ar);
        setHetiMegjelenesSzam(hetiMegjelenesSzam);
    }

    public int getHetiMegjelenesSzam() {
        return hetiMegjelenesSzam;
    }

    public void setHetiMegjelenesSzam(int hetiMegjelenesSzam) {
        if (hetiMegjelenesSzam < 4) {
            throw new IllegalArgumentException("A napilap heti megjelenési száma legalább 4 kell legyen!");
        }
        this.hetiMegjelenesSzam = hetiMegjelenesSzam;
    }

    @Override
    protected int hetiSzorzo() {
        return hetiMegjelenesSzam;
    }
}
