import random
import time
import os
import csv
from collections import defaultdict


class DictionarManager:
    def __init__(self):
        self.cuvinte_disponibile = []
        self.alfabet_romanesc = list("aăâbcdefghiîjklmnopqrsștțuvwxyz")

    def incarca_dictionar(self, cale_fisier="data/dictionar.txt"):
        if not os.path.exists(cale_fisier):
            self._creeaza_dictionar_implicit(cale_fisier)
            return self.cuvinte_disponibile

        try:
            with open(cale_fisier, 'r', encoding='utf-8') as fisier:
                continut = fisier.read().strip()

            cuvinte_unice = set()
            for linie in continut.split('\n'):
                linie_curata = linie.strip()
                if linie_curata:
                    if ',' in linie_curata:
                        cuvinte_unice.update(cuv.strip() for cuv in linie_curata.split(',') if cuv.strip())
                    else:
                        cuvinte_unice.add(linie_curata)

            self.cuvinte_disponibile = list(cuvinte_unice)
            return self.cuvinte_disponibile

        except Exception as e:
            print(f"Eroare la încărcarea dicționarului: {e}")
            return []

    def _creeaza_dictionar_implicit(self, cale_fisier):
        os.makedirs("data", exist_ok=True)
        cuvinte_implicit = [
            "casa", "masa", "carte", "parte", "mare", "cale", "om",
            "câine", "pisică", "copac", "floare", "scaun"
        ]
        with open(cale_fisier, 'w', encoding='utf-8') as f:
            f.write("\n".join(cuvinte_implicit))
        self.cuvinte_disponibile = cuvinte_implicit
        print("Dicționar implicit creat!")


class AnalizatorCuvant:
    @staticmethod
    def extrage_litere_cunoscute(pattern):
        pozitii_litere = []
        for idx, caracter in enumerate(pattern):
            if caracter != '*':
                pozitii_litere.append((idx, caracter.lower()))
        return pozitii_litere

    @staticmethod
    def obtine_litere_vizibile(pattern):
        return [caracter for caracter in pattern if caracter != '*']

    @staticmethod
    def obtine_margini_cuvant(pattern):
        prima_litera = pattern[0] if pattern[0] != '*' else ''
        ultima_litera = pattern[-1] if pattern[-1] != '*' else ''
        return prima_litera, ultima_litera


class FiltruCuvinte:
    def __init__(self, dictionar_manager):
        self.dm = dictionar_manager
    def gaseste_cuvinte_compatibile(self, lungime, pozitii_cunoscute, litere_interzise, prima_litera='',
                                    ultima_litera=''):
        cuvinte_potrivite = []

        for cuvant in self.dm.cuvinte_disponibile:
            if len(cuvant) != lungime:
                continue

            if prima_litera and cuvant[0].lower() != prima_litera.lower():
                continue

            if ultima_litera and cuvant[-1].lower() != ultima_litera.lower():
                continue

            if not self._verifica_pozitii_cunoscute(cuvant, pozitii_cunoscute):
                continue

            if self._contine_litere_interzise(cuvant, litere_interzise):
                continue

            cuvinte_potrivite.append(cuvant)

        return cuvinte_potrivite

    def _verifica_pozitii_cunoscute(self, cuvant, pozitii_cunoscute):
        for pozitie, litera in pozitii_cunoscute:
            if pozitie >= len(cuvant) or cuvant[pozitie].lower() != litera.lower():
                return False
        return True

    def _contine_litere_interzise(self, cuvant, litere_interzise):
        cuvant_lower = cuvant.lower()
        for litera in litere_interzise:
            if litera.lower() in cuvant_lower:
                return True
        return False


class CalculatorFrecvente:
    @staticmethod
    def calculeaza_prioritatea_literelor(cuvinte_candidate, litere_deja_incercate):
        frecventa_litere = defaultdict(int)
        litere_excluse = [l.lower() for l in litere_deja_incercate]

        for cuvant in cuvinte_candidate:
            for litera in set(cuvant.lower()):
                if litera not in litere_excluse:
                    frecventa_litere[litera] += 1

        litere_sortate = sorted(frecventa_litere.items(), key=lambda x: x[1], reverse=True)
        return [litera for litera, frecventa in litere_sortate]


class SolverHangman:
    def __init__(self):
        self.dm = DictionarManager()
        self.analizator = AnalizatorCuvant()
        self.filtru = FiltruCuvinte(self.dm)
        self.calculator = CalculatorFrecvente()

    def rezolva_joc(self, pattern_initial, solutie_corecta):
        litere_corecte = []
        litere_gresite = []
        secventa_incercari = []
        pattern_curent = pattern_initial

        alfabet_complet = self.dm.alfabet_romanesc

        while pattern_curent != solutie_corecta:
            pozitii_cunoscute = self.analizator.extrage_litere_cunoscute(pattern_curent)
            prima_litera, ultima_litera = self.analizator.obtine_margini_cuvant(pattern_curent)
            litere_vizibile = self.analizator.obtine_litere_vizibile(pattern_curent)

            cuvinte_candidate = self.filtru.gaseste_cuvinte_compatibile(
                len(pattern_curent), pozitii_cunoscute, litere_gresite,
                prima_litera, ultima_litera
            )

            litera_aleasa = self._alege_litera_optima(
                cuvinte_candidate, litere_corecte + litere_gresite, alfabet_complet
            )

            if not litera_aleasa:
                print(f"Nu s-au găsit litere disponibile pentru: {solutie_corecta}")
                break

            secventa_incercari.append(litera_aleasa)

            if self._este_litera_corecta(litera_aleasa, solutie_corecta):
                litere_corecte.append(litera_aleasa)
                pattern_curent = self._actualizeaza_pattern(pattern_curent, solutie_corecta, litera_aleasa)
            else:
                litere_gresite.append(litera_aleasa)

        status = "SUCCES" if pattern_curent == solutie_corecta else "ESEC"
        total_incercari = len(secventa_incercari)
        secventa_text = " ".join(secventa_incercari)

        return total_incercari, pattern_curent, status, secventa_text

    def _alege_litera_optima(self, cuvinte_candidate, litere_incercate, alfabet_complet):
        if cuvinte_candidate:
            litere_optime = self.calculator.calculeaza_prioritatea_literelor(
                cuvinte_candidate, litere_incercate
            )
            if litere_optime:
                return litere_optime[0]

        litere_ramase = [l for l in alfabet_complet if l not in litere_incercate]
        if litere_ramase:
            vocale_prioritare = ['a', 'e', 'i', 'o', 'u', 'ă', 'â', 'î']
            litere_frecvente = ['r', 't', 'n', 's', 'l', 'c', 'd', 'p', 'm']

            for vocala in vocale_prioritare:
                if vocala in litere_ramase:
                    return vocala

            for litera in litere_frecvente:
                if litera in litere_ramase:
                    return litera

            return litere_ramase[0]

        return None

    def _este_litera_corecta(self, litera, solutie_corecta):
        return litera.lower() in solutie_corecta.lower()

    def _actualizeaza_pattern(self, pattern, solutie, litera):
        nou_pattern = list(pattern)
        for i in range(len(solutie)):
            if solutie[i].lower() == litera.lower():
                nou_pattern[i] = solutie[i]
        return ''.join(nou_pattern)


class ManagerFisiere:
    @staticmethod
    def citeste_date_jocuri(cale_fisier="data/cuvinte_spanzuratoarea.txt"):
        if not os.path.exists(cale_fisier):
            ManagerFisiere._creeaza_fisier_test(cale_fisier)

        try:
            jocuri = {}
            with open(cale_fisier, 'r', encoding='utf-8-sig') as f:
                cititor = csv.reader(f, delimiter=';')
                next(cititor)

                for idx, rand in enumerate(cititor, 1):
                    if len(rand) >= 3:
                        jocuri[idx] = (rand[1], rand[2])
            return jocuri

        except Exception as e:
            print(f"Eroare la citirea fișierului: {e}")
            return {}

    @staticmethod
    def _creeaza_fisier_test(cale_fisier):
        os.makedirs("data", exist_ok=True)
        date_test = [
            "1;c***;casa", "2;m***;masa", "3;**rt*;carte",
            "4;p**t*;parte", "5;m**e;mare", "6;c**e;cale"
        ]
        with open(cale_fisier, 'w', encoding='utf-8') as f:
            f.write("game_id;pattern_initial;cuvant_tinta\n")
            f.write("\n".join(date_test))
        print("Fișier de test creat!")

    @staticmethod
    def scrie_rezultate(jocuri_rezultate, cale_iesire="results/rezultate.csv"):
        os.makedirs("results", exist_ok=True)

        with open(cale_iesire, 'w', encoding='utf-8', newline='') as f:
            scriitor = csv.writer(f)
            scriitor.writerow(["game_id", "total_incercari", "cuvant_gasit", "status", "secventa_incercari"])

            for joc_id, rezultat in jocuri_rezultate:
                scriitor.writerow([joc_id, *rezultat])

        print(f"Rezultate salvate în: {cale_iesire}")


def main():
    print("=== Solver Automat Hangman ===")

    solver = SolverHangman()
    manager_fisiere = ManagerFisiere()

    print("Se încarcă dicționarul...")
    solver.dm.incarca_dictionar()

    print("Se citesc jocurile...")
    jocuri = manager_fisiere.citeste_date_jocuri()

    if not jocuri:
        print("Nu s-au găsit date de joc!")
        return

    print(f"S-au găsit {len(jocuri)} jocuri pentru procesare...")

    rezultate = []
    total_incercari = 0
    timp_start = time.time()

    for joc_id, (pattern, solutie) in jocuri.items():
        print(f"Procesare joc {joc_id}: {pattern} -> {solutie}")

        incercari, cuvant_gasit, status, secventa = solver.rezolva_joc(pattern, solutie)
        total_incercari += incercari
        rezultate.append((joc_id, (incercari, cuvant_gasit, status, secventa)))

        print(f"  Rezultat: {cuvant_gasit} ({status}) în {incercari} încercări")

    timp_final = time.time()

    manager_fisiere.scrie_rezultate(rezultate)

    print(f"\n=== REZUMAT FINAL ===")
    print(f"Timp execuție: {timp_final - timp_start:.2f} secunde")
    print(f"Total încercări: {total_incercari}")
    print(f"Jocuri procesate: {len(jocuri)}")


if __name__ == "__main__":
    main()