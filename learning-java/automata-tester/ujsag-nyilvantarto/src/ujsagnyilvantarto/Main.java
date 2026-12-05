package ujsagnyilvantarto;

import java.io.BufferedReader;
import java.io.FileReader;

public class Main {
    public static void main(String[] args) {
        String fileUtvonal = "src/resources/ujsagok.csv";
        int sorokSzama = 0;

        try (BufferedReader br = new BufferedReader(new FileReader(fileUtvonal))) {
            while (br.readLine() != null) {
                sorokSzama++;
            }
        } catch (Exception e) {
            System.out.println("Hiba a fájl előolvasásakor: " + e.getMessage());
        }

        Ujsag[] ujsagTomb = new Ujsag[sorokSzama];
        int index = 0;

        try (BufferedReader br = new BufferedReader(new FileReader(fileUtvonal))) {
            String sor;

            while ((sor = br.readLine()) != null) {
                String[] p = sor.split("-");

                switch (p[0]) {
                    case "Ujsag":
                        ujsagTomb[index] = new Ujsag(
                                p[1],
                                p[2],
                                Integer.parseInt(p[3])
                        );
                        break;
                    case "Napilap":
                        ujsagTomb[index] = new Napilap(
                                p[1],
                                p[2],
                                Integer.parseInt(p[3]),
                                Integer.parseInt(p[4])
                        );
                        break;
                    case "Hetilap":
                        ujsagTomb[index] = new Hetilap(
                                p[1],
                                p[2],
                                Integer.parseInt(p[3]),
                                Integer.parseInt(p[4])
                        );
                        break;
                }
                index++;
            }
        } catch (Exception e) {
            e.printStackTrace();
        }

        System.out.println("=== HETILAPOK LISTÁJA ===");
        for (Ujsag u : ujsagTomb) {
            if (u instanceof Hetilap) {
                Hetilap h = (Hetilap) u;

                System.out.println("Megnevezés: " + h.getNev());
                System.out.println("Kiadó: " + h.getKiado());
                System.out.println("Alapár: " + h.getAr() + " Ft");
                System.out.println("Megjelenés napja (1-7): " + h.getHetiNap());
                System.out.println("ÁFA tartalom (5%): " + h.afaTartalomSzamit() + " Ft");
                System.out.println("Heti beszerzési költség: " + h.hetiArkalkulacio() + " Ft");
                System.out.println("----------------------------------------");
            }
        }

        System.out.println();
        System.out.println("=== MEGHATÁROZOTT NAPILAPOK LISTÁJA ===");
        for (Ujsag u : ujsagTomb) {
            if (u instanceof Napilap) {
                Napilap n = (Napilap) u;

                if (n.getHetiMegjelenesSzam() >= 6) {
                    System.out.println("Megnevezés: " + n.getNev());
                    System.out.println("Kiadó: " + n.getKiado());
                    System.out.println("Alapár: " + n.getAr() + " Ft");
                    System.out.println("Heti megjelenések száma: " + n.getHetiMegjelenesSzam());
                    System.out.println("ÁFA tartalom (5%): " + n.afaTartalomSzamit() + " Ft");
                    System.out.println("Heti beszerzési költség: " + n.hetiArkalkulacio() + " Ft");
                    System.out.println("----------------------------------------");
                }
            }
        }

        int altalanosUjsagDb = 0;

        for (Ujsag u : ujsagTomb) {
            if (u != null) {
                if (!(u instanceof Napilap) && !(u instanceof Hetilap)) {
                    altalanosUjsagDb++;
                }
            }
        }

        System.out.println();
        System.out.println("=== ÁLTALÁNOS ÚJSÁGOK STATISZTIKÁJA ===");
        System.out.println("Az összes általános újság darabszáma: " + altalanosUjsagDb + " db");
        System.out.println("----------------------------------------");

        System.out.println();
        if (ujsagTomb.length > 0 && ujsagTomb[0] != null) {
            Ujsag legdragabb = ujsagTomb[0];

            for (int i = 1; i < ujsagTomb.length; i++) {
                if (ujsagTomb[i] != null && ujsagTomb[i].getAr() > legdragabb.getAr()) {
                    legdragabb = ujsagTomb[i];
                }
            }

            System.out.println("=== LEGDRÁGÁBB ÁRÚ SAJTÓTERMÉK ===");
            System.out.println("Megnevezés: " + legdragabb.getNev());
            System.out.println("Áfatartalom (5%): " + legdragabb.afaTartalomSzamit() + " Ft");
            System.out.println("----------------------------------------");
        } else {
            System.out.println("A tároló tömb üres, nincs megjeleníthető adat.");
        }

        System.out.println();
        System.out.println("=== ELSŐ NAPILAP ADATAI ===");
        boolean talalt = false;

        for (Ujsag u : ujsagTomb) {
            if (u instanceof Napilap) {
                System.out.println("Megnevezés: " + u.getNev());
                System.out.println("Heti költség: " + u.hetiArkalkulacio() + " Ft");
                System.out.println("----------------------------------------");
                talalt = true;
                break;
            }
        }

        if (!talalt) {
            System.out.println("A fájlban nem található egyetlen napilap sem.");
            System.out.println("----------------------------------------");
        }
    }
}
