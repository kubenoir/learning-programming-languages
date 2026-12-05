package ujsagnyilvantarto;

public class Hetilap extends Ujsag {
    private int hetiNap;

    public Hetilap(String nev, String kiado, int ar, int hetiNap) {
        super(nev, kiado, ar);
        setHetiNap(hetiNap);
    }

    public int getHetiNap() {
        return hetiNap;
    }

    public void setHetiNap(int hetiNap) {
        if (hetiNap < 1 || hetiNap > 7) {
            throw new IllegalArgumentException("A hét napja csak 1 és 7 közötti érték lehet!");
        }
        this.hetiNap = hetiNap;
    }

    @Override
    protected int hetiSzorzo() {
        return 1;
    }
}
