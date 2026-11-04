# **Úloha 4: Optimalizace hejnem částic**
> Kompletní jupyter notebook včetně kódu naleznete [zde](./particle_swarm_optimization.ipynb).

## **Úvod a cíl úlohy**

Cílem úkolu je implementovat **optimalizaci hejnem částic** (*Particle Swarm Optimization*, PSO) a porovnat tři její varianty na standardních testovacích funkcích. Na rozdíl od genetického algoritmu a diferenciální evoluce zde nevznikají noví jedinci křížením a mutací. Stejné hejno **částic** se pohybuje prostorem a každá částice upravuje svou **rychlost** podle vlastní nejlepší dosud navštívené pozice (**pBest**) a nejlepší pozice ve svém sousedství (**gBest**).

V každé iteraci se rychlost a pozice částice aktualizují takto:

```math
\mathbf{v}(i+1) = w \cdot \mathbf{v}(i) + c_1 \cdot Rand \cdot (\mathbf{pBest} - \mathbf{x}(i)) + c_2 \cdot Rand \cdot (\mathbf{gBest} - \mathbf{x}(i))
```

$$\mathbf{x}(i+1) = \mathbf{x}(i) + \mathbf{v}(i+1)$$

kde $w$ je **setrvačnost**, $c_1$ **kognitivní** a $c_2$ **sociální** koeficient a $Rand$ je náhodné číslo z $[0, 1]$ generované zvlášť pro každou složku.

**Společná pravidla všech variant:**
* počáteční rychlost je nulová, $\mathbf{v}(0) = \mathbf{0}$,
* každá složka rychlosti je omezena na $v_{max} = 0.2 \cdot (max - min)$, tedy 20 % rozsahu prohledávané oblasti,
* částice smí vyletět mimo prohledávanou oblast, ale **mimo ni se neohodnocuje** (nespotřebuje evaluaci a nemění svůj pBest).

Všechny úlohy jsou řešeny pro dimenzi 10D s pevným rozpočtem 10 000 evaluací účelové funkce (MAXFES) a hejnem o velikosti 50 částic. Cílem je vždy **minimalizace** dané funkce. Výsledky jsou zprůměrovány z 10 nezávislých běhů.

## **Varianty PSO**

| Varianta | $w$ | $c_1 = c_2$ | Topologie |
| :--- | :--- | :--- | :--- |
| **Lineární w (globální)** | lineárně klesající 0.8 → 0.3 | 2 | globální (hvězda) |
| **Konstantní w (globální)** | 0.7 | 1.49618 | globální (hvězda) |
| **Konstantní w (kruhová)** | 0.7 | 1.49618 | kruhová, $N = 3$ |

* **Lineárně klesající setrvačnost:** $`w = w_{start} - (w_{start} - w_{end}) \cdot i / n`$. Na začátku velké $w$ podporuje průzkum prostoru, postupně se hejno soustředí na dolaďování. Protože se částice mimo oblast neohodnocují a počet iterací tak není předem dán, používám místo $i / n$ podíl spotřebovaných evaluací $FES / MAXFES$.
* **Globální topologie (hvězda):** gBest je nejlepší pBest celého hejna. Informace se šíří okamžitě, konvergence je rychlá, ale hrozí předčasné uvíznutí v lokálním minimu.
* **Kruhová topologie:** částice přebírá gBest jen od $N = 3$ sousedů „vlevo“ a 3 „vpravo“ (a od sebe). Sousedství je dáno indexem částice, nikoli její polohou, a je cyklické. Informace se šíří pomaleji, což udržuje diverzitu hejna.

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
| **Lineární w (globální)** | 5.20e-11 | 8.10e-10 | 1.98e-10 | 1.42e-10 | 2.12e-10 |
| **Konstantní w (globální)** | **6.41e-14** | **1.43e-12** | **6.71e-13** | **6.45e-13** | **4.36e-13** |
| **Konstantní w (kruhová)** | 8.57e-11 | 1.72e-08 | 5.26e-09 | 2.96e-09 | 6.02e-09 |

### **Rosenbrock**

| Varianta algoritmu | Nejlepší | Nejhorší | Průměr | Medián | Směrod. odchylka |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Lineární w (globální)** | 3.34 | 7.68 | 5.78 | 5.92 | **1.05** |
| **Konstantní w (globální)** | **0.0948** | 72.3 | 10.6 | **4.13** | 20.7 |
| **Konstantní w (kruhová)** | 0.840 | **6.24** | **4.30** | 4.50 | 1.80 |

### **Schwefel**

| Varianta algoritmu | Nejlepší | Nejhorší | Průměr | Medián | Směrod. odchylka |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Lineární w (globální)** | 572 | **1086** | **853** | **859** | **141** |
| **Konstantní w (globální)** | **415** | 1481 | 1009 | 1096 | 303 |
| **Konstantní w (kruhová)** | 869 | 1441 | 1063 | 1036 | 169 |

## **Konvergenční grafy**
![Sphere konvergence](./assets/sphere_convergence.png)
![Rosenbrock konvergence](./assets/rosenbrock_convergence.png)
![Schwefel konvergence](./assets/schwefel_convergence.png)

## **Závěr a shrnutí úkolu**

Experimenty ukázaly, že nastavení setrvačnosti a topologie výrazně ovlivňuje rovnováhu mezi **průzkumem** (exploration) a **dolaďováním** (exploitation). Žádná z variant nebyla nejlepší na všech funkcích.

**Konstantní w (globální)** je na začátku běhu nejrychlejší na všech funkcích, protože se informace o nejlepší pozici okamžitě šíří celým hejnem. Na unimodální **Sphere** je jednoznačně nejlepší a s průměrem $6.7 \cdot 10^{-13}$ je o 2 až 4 řády lepší než ostatní varianty. Na složitějších funkcích ale **stagnuje**. Na Rosenbrocku se křivka od cca 4 000 evaluací téměř nehýbe a výsledky mají velký rozptyl: jediný běh se přiblížil globálnímu minimu ($0.0948$), ale nejhorší běh ($72.3$) zvedl průměr na $10.6$ (medián $4.13$ je přitom nejlepší). Na Schwefelovi uvízla od cca 5 000 evaluací kolem hodnoty $1000$.

**Lineárně klesající w (globální)** díky velké počáteční setrvačnosti a $c_1 = c_2 = 2$ dlouho prohledává prostor a konverguje pomaleji. Na Sphere byla většinu běhu nejpomalejší, ale v poslední pětině, kdy se $w$ blíží $0.3$, výrazně zrychlila, předstihla kruhovou topologii a skončila na $2.0 \cdot 10^{-10}$. Na Rosenbrocku měla nejmenší rozptyl (průměr $5.78$). Na multimodálním **Schwefelovi** byla nejlepší: po cca 4 200 evaluacích předstihla konstantní globální variantu, zlepšovala se až do cca 7 000 evaluací a skončila s průměrem $853$.

**Konstantní w (kruhová)** si díky pomalejšímu šíření informace udržuje diverzitu. Na Sphere je to znát jako pomalejší konvergence (průměr $5.3 \cdot 10^{-9}$, nejhorší z trojice). Na **Rosenbrocku** se to naopak vyplatilo: po cca 2 200 evaluacích předstihla obě globální varianty a dosáhla nejlepšího průměru $4.30$ i nejlepšího nejhoršího běhu ($6.24$). Na Schwefelovi ale za daný rozpočet nepomohla a skončila s průměrem $1063$ jako nejhorší.

Na **Schwefelově funkci** žádná varianta PSO nenašla globální minimum. Výsledky (průměr $853$ až $1063$) jsou řádově srovnatelné s Rand/1 a Best/1 z předchozí úlohy a výrazně horší než jDE.

**Shrnutí:**
* **Konstantní w s globální topologií** je nejvhodnější pro jednoduché unimodální úlohy, kde rozhoduje rychlost konvergence. U složitějších funkcí hrozí předčasná konvergence a velký rozptyl mezi běhy.
* **Lineárně klesající w** zpočátku konverguje pomaleji, ale přechod od průzkumu k dolaďování přinesl nejlepší výsledky na Schwefelovi a nejstabilnější výsledky na Rosenbrocku.
* **Kruhová topologie** obětuje rychlost za diverzitu, což pomohlo na Rosenbrocku, ale na Sphere a Schwefelovi za daný rozpočet ne.

*Jelikož však vycházím pouze z 10 běhů a jedné velikosti hejna, jedná se jen o orientační srovnání, nikoli o statisticky ověřený test.*
