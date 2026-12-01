# **Úloha 6: Závěrečné srovnání algoritmů (GNBG)**
> Kompletní jupyter notebook včetně vyhodnocení naleznete [zde](./final_benchmark.ipynb).

## **Úvod a cíl úlohy**

Cílem závěrečného úkolu je porovnat všechny dosud naprogramované evoluční algoritmy na náročnějších testovacích funkcích z benchmarku **GNBG** (*Generalized Numerical Benchmark Generator*). Každý z 10 algoritmů optimalizuje každou ze 3 funkcí **31× nezávisle**. Běh končí po **500 000 evaluacích** účelové funkce, nebo dříve, pokud je rozdíl od globálního optima menší než $10^{-8}$. Cílem je vždy **minimalizace**. Výsledky jsou vyjádřeny jako chyba $f(\mathbf{x}_{best}) - f^*$.

Celý experiment obsahuje 930 běhů (až 46.5 milionu evaluací), proto jsou algoritmy přesunuty do samostatných modulů a spouští je skript, který běží paralelně a výsledky průběžně ukládá:

* [`gnbg.py`](./gnbg.py) – rychlé (vektorizované) vyhodnocení instancí GNBG. Dává stejné hodnoty jako původní implementace, ta je ale kvůli smyčkám a `np.append` při každé evaluaci pro tento rozsah příliš pomalá.
* [`algorithms.py`](./algorithms.py) – algoritmy z úloh 2–5 beze změny logiky a parametrů a společný obal účelové funkce `Problem`. Ten počítá evaluace, ukládá konvergenční křivku (každých 500 evaluací) a běh ukončí po vyčerpání rozpočtu nebo dosažení optima.
* [`run_benchmark.py`](./run_benchmark.py) – paralelní spuštění všech běhů a export výsledků do [`results/`](./results/) (`.npz` pro každou dvojici funkce–algoritmus). Už spočítané dvojice přeskakuje, výpočet lze tedy přerušit a navázat. Celý běh trval cca 60 minut na 16 jádrech.

```
.venv/Scripts/python.exe 06_final_benchmark/run_benchmark.py
```

Každý běh $r = 0, \dots, 30$ používá seed $42 + r$.

## **Porovnávané algoritmy**

| Algoritmus | NP | Parametry |
| :--- | :--- | :--- |
| **GA (Gaussova mutace)** | 50 | turnaj (3), jednobodové křížení, mutace $N(0, \sigma^2)$ s $p_m = 1/D$, $\sigma = 20$, elitismus 1 |
| **DE Rand/1** | 50 | $F = 0.5$, $CR = 0.8$ |
| **DE Best/1** | 50 | $F = 0.5$, $CR = 0.8$ |
| **jDE** | 50 | Rand/1, $F \in [0.1, 0.9]$, $CR \in [0, 1]$, $\tau_1 = \tau_2 = 0.1$ |
| **PSO lineární w (globální)** | 50 | $w$: $0.8 \to 0.3$, $c_1 = c_2 = 2$ |
| **PSO konstantní w (globální)** | 50 | $w = 0.7$, $c_1 = c_2 = 1.49618$ |
| **PSO konstantní w (kruhová)** | 50 | $w = 0.7$, $c_1 = c_2 = 1.49618$, 3 sousedé na každou stranu |
| **SOMA All-To-Random** | 25 | $PathLength = 3$, $Step = 0.11$, $PRT = 0.3$ |
| **SOMA All-To-Best** | 25 | $PathLength = 3$, $Step = 0.11$, $PRT = 0.3$ |
| **SOMA All-To-All** | 10 | $PathLength = 3$, $Step = 0.11$, $PRT = 0.3$ |

Parametry i velikosti populací jsou stejné jako v předchozích úlohách, aby byly výsledky srovnatelné.

## **Testovací funkce GNBG**

GNBG skládá funkce z komponent tvaru $\sigma + \left( \mathbb{T}(\mathbf{z})^{T} \mathbf{H} \, \mathbb{T}(\mathbf{z}) \right)^{\lambda}$, kde $\mathbf{z} = \mathbf{R} (\mathbf{x} - \mathbf{m})$ je otočená vzdálenost od minima, $\mathbf{H}$ určuje podmíněnost, $\lambda$ tvar kotliny a nelineární transformace $\mathbb{T}$ s parametry $\mu, \omega$ vytváří lokální optima. Všechny tři funkce mají jednu komponentu, dimenzi $D = 30$ a rozsah $[-100, 100]^{30}$.

* **f1** – otočená **sféra** ($\mathbf{H} = \mathbf{I}$, $\lambda = 1$): hladká, unimodální, dobře podmíněná. $f^* \approx -1081.98$.
* **f5** – unimodální, ale **špatně podmíněná** funkce ($\mathbf{H}$ v rozsahu $[0.1, 10^6]$, $\lambda = 0.05$). Téměř celý prostor je plochý a minimum leží v úzké ostré jámě. $f^* \approx -337.51$.
* **f13** – **multimodální** funkce ($\mu = 1$, $\omega = 50$) s množstvím lokálních optim a rotací provázanými proměnnými. $f^* \approx -216.73$.

*Zdroj: A. H. Gandomi, D. Yazdani, M. N. Omidvar, K. Deb, „GNBG-Generated Test Suite for Box-Constrained Numerical Global Optimization,“ arXiv:2312.07034, 2023. Parametry instancí ve složce [`gnbg/`](./gnbg/) pocházejí z původní implementace (licence GPL).*

## **Výsledky experimentů**

Statistiky konečné chyby z 31 běhů. Tučně je vyznačena nejlepší hodnota ve sloupci pro danou funkci. Hodnoty pod $10^{-8}$ (dosažení optima) se považují za stejně dobré.

| Funkce | Algoritmus | Průměr | Směrod. odchylka | Medián | Min | Max |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **f1** | **GA (Gaussova mutace)** | 5.23e-03 | 1.83e-03 | 4.82e-03 | 2.10e-03 | 0.0104 |
| **f1** | **DE Rand/1** | **8.94e-09** | **7.77e-10** | **9.03e-09** | **7.09e-09** | **9.91e-09** |
| **f1** | **DE Best/1** | 4496 | 2719 | 3652 | 483 | 11570 |
| **f1** | **jDE** | **9.07e-09** | **9.31e-10** | **9.34e-09** | **5.55e-09** | **9.99e-09** |
| **f1** | **PSO lineární w (globální)** | **9.55e-09** | **5.74e-10** | **9.78e-09** | **7.84e-09** | **9.99e-09** |
| **f1** | **PSO konstantní w (globální)** | **9.60e-09** | **2.87e-10** | **9.64e-09** | **8.71e-09** | **9.99e-09** |
| **f1** | **PSO konstantní w (kruhová)** | **9.38e-09** | **5.05e-10** | **9.48e-09** | **7.75e-09** | **9.98e-09** |
| **f1** | **SOMA All-To-Random** | **9.88e-09** | **1.36e-10** | **9.91e-09** | **9.40e-09** | **1.00e-08** |
| **f1** | **SOMA All-To-Best** | **9.82e-09** | **3.11e-10** | **9.93e-09** | **8.40e-09** | **1.00e-08** |
| **f1** | **SOMA All-To-All** | **9.91e-09** | **1.18e-10** | **9.95e-09** | **9.35e-09** | **1.00e-08** |
| **f5** | **GA (Gaussova mutace)** | 1.55 | 0.0355 | 1.55 | 1.47 | 1.62 |
| **f5** | **DE Rand/1** | **0.0689** | 0.0345 | 0.0825 | **0** | 0.108 |
| **f5** | **DE Best/1** | 2.91 | 0.0807 | 2.92 | 2.77 | 3.08 |
| **f5** | **jDE** | 0.0797 | **0.0153** | **0.0820** | **0** | **0.0932** |
| **f5** | **PSO lineární w (globální)** | 1.29 | 0.113 | 1.31 | 0.961 | 1.42 |
| **f5** | **PSO konstantní w (globální)** | 1.24 | 0.152 | 1.29 | 0.898 | 1.42 |
| **f5** | **PSO konstantní w (kruhová)** | 1.23 | 0.152 | 1.29 | 0.745 | 1.39 |
| **f5** | **SOMA All-To-Random** | 1.50 | 0.0670 | 1.50 | 1.33 | 1.64 |
| **f5** | **SOMA All-To-Best** | 1.25 | 0.141 | 1.26 | 0.917 | 1.65 |
| **f5** | **SOMA All-To-All** | 1.37 | 0.0672 | 1.35 | 1.25 | 1.53 |
| **f13** | **GA (Gaussova mutace)** | 2157 | 494 | 2205 | 763 | 3082 |
| **f13** | **DE Rand/1** | 10548 | 3195 | 9954 | 5487 | 20927 |
| **f13** | **DE Best/1** | 11731 | 12853 | 3963 | 1140 | 45815 |
| **f13** | **jDE** | 1920 | 707 | 1759 | 667 | 3572 |
| **f13** | **PSO lineární w (globální)** | 4854 | 5108 | 3315 | 1345 | 29914 |
| **f13** | **PSO konstantní w (globální)** | 1730 | 541 | 1666 | 864 | 2954 |
| **f13** | **PSO konstantní w (kruhová)** | **1128** | **270** | **1204** | **482** | **1652** |
| **f13** | **SOMA All-To-Random** | 15122 | 4834 | 14860 | 6513 | 24329 |
| **f13** | **SOMA All-To-Best** | 9388 | 3894 | 8709 | 3085 | 17187 |
| **f13** | **SOMA All-To-All** | 13568 | 3768 | 13387 | 7828 | 22013 |

Počet běhů, ve kterých algoritmus dosáhl optima (chyba $< 10^{-8}$), a průměrný počet evaluací, který k tomu potřeboval (uvedeny jsou jen algoritmy s alespoň jedním úspěšným během):

| Funkce | Algoritmus | Úspěšné běhy | Průměrný počet evaluací do dosažení optima |
| :--- | :--- | :--- | :--- |
| f1 | DE Rand/1 | 31/31 | 39 781 |
| f1 | jDE | 31/31 | 26 646 |
| f1 | PSO lineární w (globální) | 31/31 | 201 274 |
| f1 | PSO konstantní w (globální) | 31/31 | 23 883 |
| f1 | PSO konstantní w (kruhová) | 31/31 | 34 883 |
| f1 | SOMA All-To-Random | 31/31 | 399 903 |
| f1 | SOMA All-To-Best | 31/31 | 192 051 |
| f1 | SOMA All-To-All | 31/31 | 374 642 |
| f5 | DE Rand/1 | 6/31 | 422 889 |
| f5 | jDE | 1/31 | 323 465 |

## **Konvergenční grafy**

Průměrná nejlepší chyba z 31 běhů v závislosti na počtu evaluací účelové funkce (osa Y v logaritmickém měřítku, zdola omezená hodnotou $10^{-8}$).

![f1 konvergence](./assets/f1_convergence.png)
![f5 konvergence](./assets/f5_convergence.png)
![f13 konvergence](./assets/f13_convergence.png)

## **Bonus: Friedmanův test**

Pro celkové seřazení algoritmů napříč funkcemi jsem použil neparametrický **Friedmanův test**. Ten neporovnává samotné chyby, které se mezi funkcemi liší o mnoho řádů, ale jen **pořadí** algoritmů v jednotlivých blocích. Blok je dvojice (funkce, běh $r$), běh $r$ všech algoritmů používá stejný seed. Bloků je tedy $N = 3 \cdot 31 = 93$. Chyby pod $10^{-8}$ se považují za shodné, takže na f1 sdílí 8 algoritmů pořadí $4.5$. Při zamítnutí nulové hypotézy (všechny algoritmy jsou rovnocenné) následuje **Nemenyiho post-hoc test**. Dva algoritmy se liší významně, pokud se jejich průměrná pořadí liší alespoň o $CD = q_{0.05} \sqrt{k(k+1)/(6N)}$, kde $q_{0.05} = 3.164$ pro $k = 10$.

| Pořadí | Algoritmus | f1 | f5 | f13 | **Průměrné pořadí** |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1. | **jDE** | 4.50 | 1.42 | 3.19 | **3.04** |
| 2. | **PSO konstantní w (kruhová)** | 4.50 | 4.35 | 1.26 | **3.37** |
| 3. | **PSO konstantní w (globální)** | 4.50 | 4.74 | 2.77 | **4.01** |
| 4. | **DE Rand/1** | 4.50 | 1.58 | 7.55 | **4.54** |
| 5. | **PSO lineární w (globální)** | 4.50 | 5.23 | 5.10 | **4.94** |
| 6. | **SOMA All-To-Best** | 4.50 | 4.71 | 7.19 | **5.47** |
| 7. | **SOMA All-To-All** | 4.50 | 6.16 | 8.52 | **6.39** |
| 8. | **SOMA All-To-Random** | 4.50 | 8.03 | 8.90 | **7.15** |
| 9. | **GA (Gaussova mutace)** | 9.00 | 8.77 | 3.84 | **7.20** |
| 10. | **DE Best/1** | 10.00 | 10.00 | 6.68 | **8.89** |

Friedmanův test: $\chi^2_F = 390.7$, $p = 1.31 \cdot 10^{-78}$, kritický rozdíl $CD = 1.40$ ($\alpha = 0.05$). V diagramu kritického rozdílu spojují červené čáry skupiny algoritmů, mezi kterými rozdíl **není** statisticky významný.

![Diagram kritického rozdílu](./assets/friedman_cd.png)

## **Závěr a shrnutí úkolu**

**Žádný z algoritmů nebyl nejlepší na všech třech funkcích.** Každá funkce odhalila jinou slabinu a pořadí algoritmů se mezi funkcemi výrazně měnilo.

**f1 (otočená sféra):** optima dosáhlo ve všech 31 bězích **8 z 10 algoritmů**, rozhodovala tedy rychlost. Nejrychlejší byly PSO s konstantním $w$ (globální, cca 23 900 evaluací), jDE (26 600), PSO s kruhovou topologií (34 900) a DE Rand/1 (39 800). PSO s lineárním $w$ (201 000) začne rychle konvergovat až s klesající setrvačností. SOMA dosáhla optima také vždy, ale pomaleji (All-To-Best 192 000, All-To-All 375 000, All-To-Random 400 000 evaluací). **GA** skončil na chybě $5.23 \cdot 10^{-3}$, protože pevné $\sigma = 20$ neumožňuje jemné doladění. **DE Best/1** předčasně zkonvergovala během prvních cca 10 000 evaluací (chyba $4\,496$), stejně jako v úloze 3.

**f5 (špatně podmíněná, $\lambda = 0.05$):** uspěly jen **DE Rand/1** (průměr $0.0689$) a **jDE** ($0.0797$). Ostatní algoritmy skončily na chybě $1.2$ až $2.9$. Chyba je kvůli $\lambda = 0.05$ 20. odmocninou z $\mathbf{z}^T \mathbf{H} \mathbf{z}$. Posunutí každé souřadnice optima jen o nejmenší krok v přesnosti `double` (cca $1.4 \cdot 10^{-14}$) dává chybu cca $0.086$, takže DE Rand/1 a jDE našly optimum **na hranici strojové přesnosti**. Chyby $0$ (6 běhů Rand/1, 1 běh jDE) jsou bitově přesné zásahy optima. Naopak chyba $1.25$ odpovídá $\mathbf{z}^T \mathbf{H} \mathbf{z} \approx 87$. Všechny varianty PSO rychle klesly a po cca 20 000–30 000 evaluacích stagnovaly kolem $1.25$ (s lineárním $w$ až po cca 200 000), hejno se v úzkém údolí stáhne dřív, než najde jeho dno. jDE byla rychlejší než Rand/1 a kolem 320 000 evaluací narazila na hranici přesnosti. Rand/1 ji dostihla po cca 415 000 evaluacích.

**f13 (multimodální):** žádný algoritmus se k optimu nepřiblížil (nejlepší běh $482$). Nejlepší byla ve všech statistikách **PSO s kruhovou topologií** (průměr $1\,128$), kterou pomalejší šíření informace chrání před uvíznutím. Po cca 90 000 evaluacích předstihla PSO s globální topologií, ta po cca 40 000 evaluacích uvízla na $1\,730$. **GA** ($2\,157$) byl na prvních cca 40 000 evaluacích nejrychlejší, protože velké skoky mutace přeskakují lokální optima, pak ale stagnoval. **jDE** ($1\,920$) se zlepšovala po celý běh a GA předstihla po cca 410 000 evaluacích. DE Rand/1 ($10\,548$) a všechny strategie SOMA ($9\,388$ až $15\,122$) byly výrazně horší. Průměry DE Best/1 ($11\,731$) a PSO s lineárním $w$ ($4\,854$) zkreslují jednotlivé špatné běhy, mediány jsou $3\,963$ a $3\,315$.

**Srovnání s předchozími úlohami:** potvrdila se stagnace DE Best/1 (úloha 3) i robustnost jDE a kruhová topologie PSO, nejlepší na Rosenbrocku v úloze 4, byla nejlepší i na f13. Naopak SOMA All-To-Best, v úloze 5 na Schwefelovi lepší než PSO i DE Rand/1, skončila na f13 v dolní polovině. Parametry z 10D úloh pro 30D zřejmě nestačí.

**Friedmanův test** potvrdil, že algoritmy rovnocenné nejsou ($p \approx 10^{-78}$). Celkově nejlépe vychází **jDE** (průměrné pořadí $3.04$), následují PSO s konstantním $w$ a kruhovou ($3.37$) a globální topologií ($4.01$). Tyto tři algoritmy dělí méně než $CD = 1.40$, statisticky je tedy rozlišit nelze. jDE je ale významně lepší než DE Rand/1 ($4.54$) a všechny další algoritmy. jDE vyhrála díky vyrovnanosti: na f5 byla první a na f13 třetí, zatímco PSO s kruhovou topologií na f13 jasně vyhrála, ale na f5 byla až uprostřed. Na f1 se většina algoritmů dělí o shodné pořadí, celkové pořadí tedy určují hlavně f5 a f13. **DE Best/1** ($8.89$) je významně horší než všech devět ostatních algoritmů.

**Shrnutí:**
* **jDE** byla nejrobustnějším algoritmem: na f1 i f5 patřila k nejlepším a na f13 byla třetí s křivkou, která stále klesala.
* **DE Rand/1** vyniká na unimodálních funkcích (f5 nejlepší průměr), na multimodální f13 je ale pomalá.
* **PSO s konstantním $w$** (zejména **kruhová topologie**) je nejrychlejší na f1 a nejlepší na f13, na špatně podmíněné f5 ale předčasně stagnuje.
* **SOMA** dosáhla optima na f1, ale pomalu, a na f5 i f13 zaostala.
* **GA** dobře prohledává prostor (f13), ale bez adaptace mutace nedokáže řešení doladit.
* **DE Best/1** předčasně konverguje na všech funkcích a dopadla celkově nejhůře.

*Výsledky vycházejí z 31 běhů na třech funkcích a z parametrů převzatých z předchozích úloh bez ladění pro 30D. Ani Friedmanův test nelze zobecnit mimo tuto sadu funkcí, jde tedy o orientační srovnání.*
