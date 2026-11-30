# **Úloha 5: Algoritmus SOMA**
> Kompletní jupyter notebook včetně kódu naleznete [zde](./self_organizing_migrating_algorithm.ipynb).

## **Úvod a cíl úlohy**

Cílem úkolu je implementovat **samoorganizující se migrační algoritmus** (*Self-Organizing Migrating Algorithm*, SOMA) a porovnat jeho tři strategie na standardních testovacích funkcích. SOMA je hejnový algoritmus: nevznikají v něm potomci křížením, ale jedinci populace **migrují** prostorem. V každé migraci jedinec „putuje“ po přímce směrem k vybranému jedinci, tzv. **Leaderovi**, v pravidelných krocích ohodnocuje pozice na své cestě a nakonec se přesune na nejlepší z nich (pokud je lepší než jeho výchozí pozice).

Nová pozice $i$-tého jedince v dimenzi $j$ při kroku $t$ je:

$$x_{i,j}^{ML+1} = x_{i,j,start}^{ML} + \left(x_{L,j}^{ML} - x_{i,j,start}^{ML}\right) \cdot t \cdot PRTVector_j$$

kde $x_L$ je pozice Leadera a $t$ nabývá hodnot $Step, 2 \cdot Step, \dots, PathLength$. Pro $PathLength > 1$ jedinec Leadera „přeskočí“ a prohledává i prostor za ním. **PRTVector** je binární perturbační vektor napodobující mutaci: $PRTVector_j = 1$, pokud $rand_j < PRT$, jinak $0$. Jedinec se tak pohybuje jen v náhodně vybraném podprostoru.

**Společná pravidla všech strategií:**
* PRTVector se generuje jednou pro celou cestu jedince k Leaderovi (jako ve schématu algoritmu). Obsahuje vždy alespoň jednu jedničku.
* Výchozí pozice ($t = 0$) se znovu neohodnocuje.
* Složky, které vyjdou mimo prohledávanou oblast, se nahradí náhodnou hodnotou z oblasti.
* Jedinou ukončovací podmínkou je rozpočet evaluací, parametr MinDiv nepoužívám.

Všechny úlohy jsou řešeny pro dimenzi 10D s pevným rozpočtem 10 000 evaluací účelové funkce (MAXFES). Cílem je vždy **minimalizace** dané funkce. Výsledky jsou zprůměrovány z 10 nezávislých běhů.

## **Strategie SOMA**

* **All-To-Random:** na začátku každé migrace se náhodně vybere jeden Leader ze všech jedinců a ostatní migrují k němu. Klade důraz na průzkum prostoru.
* **All-To-Best** (v přednášce *All To One*): Leaderem je v každé migraci jedinec s nejlepší hodnotou účelové funkce. Populace se rychle stahuje k nejlepšímu řešení.
* **All-To-All:** každý jedinec migruje ke všem ostatním, každá cesta začíná z jeho původní pozice a jedinec si pamatuje nejlepší bod ze všech cest. Pozice se aktualizují až po migraci celé populace.

Jedna migrace stojí $CFE_{ATB/ATR} = (PopSize - 1) \cdot PathLength / Step$, resp. $CFE_{ATA} = PopSize \cdot (PopSize - 1) \cdot PathLength / Step$ evaluací. Podle doporučení z přednášky proto All-To-All používá menší populaci.

| Strategie | PopSize | PathLength | Step | PRT | Evaluací na migraci | Počet migrací (10 000 FES) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **All-To-Random** | 25 | 3 | 0.11 | 0.3 | 648 | ≈ 15 |
| **All-To-Best** | 25 | 3 | 0.11 | 0.3 | 648 | ≈ 15 |
| **All-To-All** | 10 | 3 | 0.11 | 0.3 | 2 430 | ≈ 4 |

## **Účelové funkce využité pro porovnání přístupů**

* **Sphere funkce:**
  * Nejjednodušší testovací funkce. Je hladká, spojitá, konvexní a unimodální.
  * Globální minimum leží v bodě $(0, \dots, 0)$, rozsah $[-5.12, 5.12]$.
* **Rosenbrockova funkce:**
  * Globální minimum leží v úzkém, rovinatém, parabolickém údolí. Nalezení údolí je snadné, ale postupovat jím k optimu je obtížné.
  * Globální minimum leží v bodě $(1, \dots, 1)$, rozsah $[-5, 10]$.
* **Schwefelova funkce:**
  * Vysoce multimodální funkce s mnoha hlubokými lokálními minimy, která jsou od sebe daleko. Globální minimum leží blízko okraje prohledávaného prostoru.
  * Globální minimum leží v bodě $(420.9687, \dots, 420.9687)$, rozsah $[-500, 500]$.

## **Výsledky experimentů**

### **Sphere**

| Varianta algoritmu | Nejlepší | Nejhorší | Průměr | Medián | Směrod. odchylka |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **All-To-Random** | 0.0434 | 0.727 | 0.281 | 0.295 | 0.213 |
| **All-To-Best** | **0.0168** | **0.105** | **0.0381** | **0.0293** | **0.0256** |
| **All-To-All** | 0.696 | 2.33 | 1.56 | 1.47 | 0.560 |

### **Rosenbrock**

| Varianta algoritmu | Nejlepší | Nejhorší | Průměr | Medián | Směrod. odchylka |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **All-To-Random** | 208 | 1324 | 643 | 640 | 333 |
| **All-To-Best** | **52.0** | **220** | **133** | **130** | **55.3** |
| **All-To-All** | 453 | 4363 | 1269 | 1028 | 1086 |

### **Schwefel**

| Varianta algoritmu | Nejlepší | Nejhorší | Průměr | Medián | Směrod. odchylka |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **All-To-Random** | 89.0 | 415 | 251 | 243 | 111 |
| **All-To-Best** | **10.8** | **226** | **115** | **116** | **84.1** |
| **All-To-All** | 566 | 860 | 766 | 803 | 85.0 |

## **Konvergenční grafy**
![Sphere konvergence](./assets/sphere_convergence.png)
![Rosenbrock konvergence](./assets/rosenbrock_convergence.png)
![Schwefel konvergence](./assets/schwefel_convergence.png)

## **Závěr a shrnutí úkolu**

Volba strategie, tedy **ke komu** jedinci migrují, zásadně ovlivňuje výsledek. Na rozdíl od předchozích úloh zde byla jedna strategie nejlepší na všech třech funkcích ve všech statistikách.

**All-To-Best** byla nejlepší na všech funkcích. Na prvních cca 1 000 evaluacích se od All-To-Random téměř neliší, pak se ale začne vzdalovat a rozdíl se do konce běhu zvětšuje. Na Sphere dosáhla průměru $0.0381$, na Rosenbrocku $133$ a na **Schwefelovi** $115$, nejlepší běh se s hodnotou $10.8$ dostal až do blízkosti globálního minima. Přestože všichni migrují k jedinému nejlepšímu, nedošlo k předčasné stagnaci jako u Best/1 v úloze 3: křivky klesají až do konce rozpočtu. Diverzitu udržuje perturbační vektor PRT a délka cesty $PathLength = 3$, díky které jedinci Leadera přeskakují.

**All-To-Random** byla po celý běh druhá. Na Schwefelovi byla v úplném začátku (cca prvních 800 evaluací) nepatrně lepší než All-To-Best a na Rosenbrocku se s ní držela do cca 2 200 evaluací. Dlouhodobě ale migrace k náhodnému (často špatnému) jedinci zpomaluje dolaďování a výsledky jsou 2× až 7× horší než u All-To-Best.

**All-To-All** byla nejhorší na všech funkcích. Jedna migrace stojí $2\,430$ evaluací, takže populace stihla jen 4 migrace (ostatní strategie cca 15), a pozice se navíc aktualizují až po migraci celé populace. Na Rosenbrocku je průměr $1269$ zkreslen jedním špatným během ($4363$), medián je $1028$.

U všech strategií křivky na konci rozpočtu stále klesají, žádná tedy nezkonvergovala. Na **Sphere a Rosenbrocku** jsou všechny strategie SOMA výrazně horší než PSO z úlohy 4 i DE z úlohy 3. Na multimodálním **Schwefelovi** je naopak All-To-Best ($115$) i All-To-Random ($251$) výrazně lepší než všechny varianty PSO (průměr $853$ až $1063$) i Rand/1 a Best/1 (průměr $1281$ a $1007$). Lepšího výsledku zatím dosáhla jen adaptivní jDE (průměr $50.6$).

**Shrnutí:**
* **All-To-Best** je za daného rozpočtu nejlepší strategií na všech testovacích funkcích a díky perturbaci PRT nestagnuje ani na multimodálním Schwefelovi.
* **All-To-Random** více prohledává prostor, ale náhodný Leader zpomaluje konvergenci, takže za omezený rozpočet zaostává.
* **All-To-All** je nejdražší strategie a při 10 000 evaluacích stihne jen několik migrací, proto skončila nejhůře.

*Jelikož však vycházím pouze z 10 běhů a jednoho nastavení parametrů (PathLength, Step, PRT a velikost populace), jedná se jen o orientační srovnání, nikoli o statisticky ověřený test.*
