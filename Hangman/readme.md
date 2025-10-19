Structura Proiectului Hangman
Lab1/
├── data/
│ ├── cuvinte_spanzuratoarea.txt
│ └── dictionar.txt
├── docs/
│ └── prezentare.pptx
├── results/
│ └── rezultate.csv
├── src/
│ └── main.py
├── requirements.txt
└── README.md   


Descriere Fisiere

Fisiere de Intrare
data/cuvinte_spanzuratoarea.txt - Contine 100 de jocuri Hangman cu pattern-uri si solutii

data/dictionar.txt - Dictionar roman extins cu aproximativ 80,000 de cuvinte



Fisiere de Iesire
results/rezultate.csv - Rezultatele finale cu cuvintele ghicite si secventele de litere folosite

Cod Sursa
src/main.py - Aplicatia principala care implementeaza algoritmul de rezolvare

Cum Functioneaza
Solver-ul analizeaza pattern-urile de litere cunoscute si foloseste un dictionar extins pentru a gasi cuvintele potrivite. Algoritmul selecteaza literele cele mai probabile bazandu-se pe frecventa lor in limba romana.

Performanta
Cuvinte Rezolvate: 100/100

Total Incercari: 1356

Timp Executie: 183.43 secunde

