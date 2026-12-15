# Teema: Aktsiahinna analüüs liikuvate keskmiste abil
# Autorid: Norman Soodla, Karl Oskar Veidebaum
# Allikad: yfinance, pandas ja matplotlib dokumentatsioon; Claude (vt README)

import yfinance as yf # Impordib Yahoo Finance'i teegi, et saaksime aktsiaandmeid alla laadida.
import pandas as pd # Impordib Pandas teegi, et saaksime andmeid töödelda ja analüüsida.
import matplotlib.pyplot as plt # Impordib Matplotlib teegi, et saaksime andmeid visualiseerida.
from datetime import datetime # Impordib datetime teegi, et saaksime kuupäevi töödelda.

def laadi_andmed(tähis, algus, lõpp): # Defineerib funktsiooni parameetritega tähis, algus, lõpp.
    """Laadib Yahoo Finance'ist aktsia hinnaandmed antud ajavahemikus.
    Tagastab pandas DataFrame'i või None, kui andmeid ei leitud või tekkis viga."""
    
    try: # Alustab veakäsitlust, et programm ei katkeks vea tekkimisel.
        andmed = yf.download( # Laeb valitud aktsia andmed tabelina alla.
            tähis, # Määrab, milise aktsia andmeid soovitakse.
            start=algus, # Määrab andmete alguskuupäeva.
            end=lõpp, # Määrab andmete lõppkuupäeva.(See päev ise hulka ei kuulu.)
            auto_adjust=True, # Korrigeerib andmeid, avrestades dividendide ja aktsiasplittide mõju
            progress=True # Näitab terminalis kasutajale allalaadimise edenemist.
        )

        if andmed.empty: # Kontrollib, kas allalaaditud tabel on tühi, mis tähendab, et andmeid ei leitud.
            raise ValueError("Aktsia andmeid ei leitud.") # Tekitab vea, kui andmeid ei leitud.

        return andmed # Tagastab allalaaditud andmed.
    except Exception as viga:
        print("Andmete laadimisel tekkis viga ", viga)
        return None
def liikuv_keskmine(hinnad, n):     #hinnad on hindade järjend, n on paevade arv
     """Arvutab hindade n-päeva liikuva keskmise.
    Tagastab hindadega sama pika järjendi, mille esimesed n-1 väärtust on None."""
    
    tulemus = []                    #järjend, kuhu salvestatakse liikuvate keskmiste väärtused
    for i in range(len(hinnad)):    #tsükkel, et luua keskmiste järjend
        if i >= n - 1:              #n-1, sest esimene liikuv keskmine saab tekkida alles siis, kui on olemas n väärtust ning indeksid algavad 0-st
            arit = float(sum(hinnad[i + 1 - n:i + 1]) / n)        #summa n väärtusest õiges vahemikus, jagatud n-ga, i + 1, sest i on indeks, mis algab 0-st
            tulemus.append(arit)      #lisame arvutatud keskmise tulemuste järjendisse
        else:
            tulemus.append(None)        #kui liikuv keskmine ei ole võimalik, lisame None, et järjend säilitaks oma pikkuse
    return tulemus                      #funktsioon tagastab liikuvate keskmiste järjendi


def signaalid(MAx, MAy):    #MAx on pikema perioodi keskmiste jarjend, MAy on lühema perioodi keskmiste jarjend, mõlemad on endiselt hinnad järjendiga sama pikkused
    """Leiab ostu- ja müügisignaalid pika (MAx) ja lühikese (MAy) liikuva keskmise ristumistest.
    Tagastab sama pika järjendi väärtustega 'buy', 'sell', 'neutral' või None."""
    
    signaalid = [None]      #järjend, kuhu salvestatakse signaalid, alguses None, sest päeval 0 signaali ei saa olla, sest pole eelmist päeva
    eelmine = None          #muutuja, mis salvestab eelmise signaali oleku, et seda järgmisega võrrelda ja potentsiaalne üleminek tuvastada, alguses None, sest i - 1 korral tuleks i = -1 ning alguses pole varasemaid olekuid teada

    for i in range(1, len(MAx)):
        if MAx[i-1] is None:        #kontrollib, kas eelmine liikuv keskmine on None, kui on, siis ei saa teda järgmisega võrrelda, seega lisame None signaalide järjendisse ja jätkame järgmise iteratsiooniga
            signaalid.append(None)
            continue

        if MAx[i-1] is not None: #kuna esimese sobiva keskmise korral pole muutujale eelmine veel eelmise olekut, siis määrame selle vastavalt sellele, kas MAx on suurem või väiksem kui MAy
            if MAx[i-1] > MAy[i-1]:    
                eelmine = 'all'
            elif MAx[i-1] < MAy[i-1]:
                eelmine = 'yleval'
            else:
                eelmine = 'neutral'

        if MAx[i] == MAy[i]:        #kuigi võrdus on ujukomadega praktiliselt võimatu, pidasin vajalikuks selle lisada, et vältida ka ebatõenäolistes olukordades vigu ja vale signaalide genereerimist, kui tegu on vaid puutega
            signaalid.append('neutral')
            continue
        else:
            if MAx[i] > MAy[i]:     #kui erandid on kontrollitud, siis määrame oleku
                olek = 'all'
            else:
                olek = 'yleval'

        if eelmine == 'all' and olek == 'yleval':   #võrdleme eelmist ja praegust olekut, et tuvastada üleminekud
            signaalid.append('buy')
        elif eelmine == 'yleval' and olek == 'all':
            signaalid.append('sell')
        elif eelmine == 'neutral':                  #juhul, kui eelmine olek oli võrdne, kontrollime üle-eelmist päeva, et eristada ristumist puutest
            if olek == 'all':
                if i >= 2 and MAx[i-2] is not None and MAx[i-2] > MAy[i-2]:
                    signaalid.append(None)
                else:
                    signaalid.append('sell')
            else:
                if i >= 2 and MAx[i-2] is not None and MAx[i-2] < MAy[i-2]:
                    signaalid.append(None)
                else:
                    signaalid.append('buy')

        else:       #kui üleminekut ei toimu ehk praegune on ikka eelmisest all/üleval, siis lisame None, et järjend säilitaks oma pikkuse
            signaalid.append(None)

        eelmine = olek      #omistame muutujale eelmine praeguse oleku, et seda järgmise iteratsiooni puhul võrrelda
    return signaalid        #funktsioon tagastab signaalide järjendi, mis on sama pikk kui sisendjärjendid

def küsi_tähis(): # Küsib kasutajalt aktsia sümbolit ja kontrollib seda.
    """Küsib kasutajalt aktsia sümbolit, kuni see pole tühi. Tagastab selle suurtähtedega."""
    
    while True:
        tähis = input("Sisesta aktsia sümbol (näiteks AAPL või MSFT): ").strip().upper() # Küsib kasutajalt aktsia tähist.

        if tähis != "": # Kontrollib, et sisestus tühi poleks.
            return tähis # Kui sisestus pole tühi, tagastab selle.
        else:
            print("Sisestus ei tohi olla tühi. Palun proovi uuesti.") # Kui sisestus on tühi, kuvab teate ja palub uuesti proovida.

def küsi_kuupäev(tekst): # Küsib kasutajalt kuupäeva ja kontrollib selle formaati.
    """Küsib kasutajalt kuupäeva (näidates teksti `tekst`), kuni see on kujul AAAA-KK-PP.
    Tagastab kuupäeva sõnena."""
    
    while True:
        kuupäev = input(tekst).strip()

        try:
            datetime.strptime(kuupäev, "%Y-%m-%d") # Kontrollib, kas kuupäev on õiges formaadis.
            return kuupäev # Kui kuupäev on õiges formaadis, tagastab selle.
        except ValueError:
            print("Kuupäev peab olema formaadis AAAA-KK-PP. Palun proovi uuesti.") # Kui kuupäev pole õiges formaadis, kuvab teate ja palub uuesti proovida.

def küsi_kuupäevad(): # Kontrollib, et algus kuupäev oleks enne lõppkuupäeva.
    """Küsib algus- ja lõppkuupäeva, kuni algus on enne lõppu. Tagastab paari (algus, lõpp)."""
    
    while True:
        algus = küsi_kuupäev("Sisesta alguskuupäev (AAAA-KK-PP): ")
        lõpp = küsi_kuupäev("Sisesta lõppkuupäev (AAAA-KK-PP): ")
        if algus < lõpp:
            return algus, lõpp
        else:
            print("Alguskuupäev peab olema enne lõppkuupäeva. Palun proovi uuesti.")

def küsi_periood(tekst): # Küsib kasutajatlt liikuva keskmise perioodi ja kontrollib selle formaati.
      """Küsib liikuva keskmise perioodi, kuni see on täisarv, mis on suurem kui 1. Tagastab selle."""
    
    while True:
        try:
            periood = int(input(tekst)) # Küsib kasutajalt perioodi ja teisendab selle täisarvuks.
            if periood > 1:
                return periood
            else:
                print("Periood peab olema suurem kui 1. Palun proovi uuesti.")
        except ValueError:
            print("Periood peab olema naturaalarv. Palun proovi uuesti.")

def küsi_perioodid():
    """Küsib lühikese ja pika perioodi, kuni lühike on pikast väiksem.
    Tagastab paari (lühike_n, pikk_n)."""
    
    while True:
        lühike_n = küsi_periood("Sisesta lühiajalise liikuva keskmise periood (naturaalarv, mis on suurem kui 1, nt. 20): ")
        pikk_n = küsi_periood("Sisesta pikaajalise liikuva keskmise periood (naturaalarv, mis on suurem kui 1, nt. 50): ")
        if lühike_n < pikk_n:
            return lühike_n, pikk_n
        else:
            print("Lühiajaline periood peab olema väiksem kui pikaajaline periood. Palun proovi uuesti.")

def prindi_tulemused (tehingud, kapital, kapital_bh, kuupäevad):
    """Prindib strateegia ja buy-and-hold'i tootluse ning suurima languse
    ja seejärel kõikide tehingute tabeli koos kuupäevade, hindade ja tulemustega."""
    
    strateegia_tootlus = tootlus(kapital)
    bh_tootlus = tootlus(kapital_bh)

    strateegia_langus = suurim_langus(kapital)
    bh_langus = suurim_langus(kapital_bh)

    print("\n Aktsiaanalüüsi tulemused")
   
    print("\n Strateegiate tulemused")
    print(f"Liikuvate keskmiste strateegia tootlus: {strateegia_tootlus:+.1%}")
    print(f"Buy and Hold strateegia tootlus: {bh_tootlus:+.1%}")
    print(f"Liikuvate keskmiste strateegia suurim langus: {strateegia_langus:.1%}")
    print(f"Buy and Hold strateegia suurim langus: {bh_langus:.1%}")

    print("\n Tehingute ajalugu:")

    if len(tehingud) == 0:
        print("Antud ajavahemikus tehinguid ei toimunud.")
    else:
        i = 1
        for tehing in tehingud:
            ostukuupäev = kuupäevad[tehing['ost']].date() # 'ost' on päeva indeks, mitte kuupäev

            if tehing['myyk'] is None:
                müügikuupäev = '(avatud)'
            else:
                müügikuupäev = kuupäevad[tehing['myyk']].date()

            print(f'{i}. Ost: {ostukuupäev} hinnaga {tehing["ostuhind"]:.2f} $ | Müük: {müügikuupäev} hinnaga {tehing["myygihind"]:.2f} $ | Tulemus: {tehing["tulemus"]:+.1%}')
            i += 1

def joonista_graafik(kuupäevad, hinnad, lühike_keskmine, pikk_keskmine, signaalid, kapital, kapital_bh):
    """Joonistab kaks graafikut: üleval hind, liikuvad keskmised ja signaalid (▲ ost, ▼ müük),
    all strateegia ja buy-and-hold'i portfelli väärtus ajas."""
    
    joonis, (ülemine, alumine) = plt.subplots(2, 1, figsize=(12, 8), sharex=True)
    ülemine.plot(kuupäevad, hinnad, label='Sulgemishind')
    ülemine.plot(kuupäevad, lühike_keskmine, label='Lühike keskmine')
    ülemine.plot(kuupäevad, pikk_keskmine, label='Pikk keskmine')

    for i in range(len(signaalid)):
        if signaalid[i] == 'buy':
            ülemine.scatter(kuupäevad[i], hinnad[i], marker='^', color='green', s=100, zorder=3) #ROheline nool üles, osta
        elif signaalid[i] == 'sell':
            ülemine.scatter(kuupäevad[i], hinnad[i], marker='v', color='red', s=100, zorder=3) #Punane nool alla, müü

    ülemine.set_title('Aktsia hind ja liikuvad keskmised')
    ülemine.set_ylabel('Hind ($)')
    ülemine.legend()

    alumine.plot(kuupäevad, kapital, label='Liikuvate keskmiste strateegia')
    alumine.plot(kuupäevad, kapital_bh, label='Buy and Hold strateegia')
    alumine.set_title('Portfelli väärtus')
    alumine.set_xlabel('Kuupäev')
    alumine.set_ylabel('Väärtus ($)')
    alumine.legend()

    plt.tight_layout()
    plt.show()

def backtest(hinnad, signaalid, algkapital=1000, kulu=0.001): #Simuleerib kauplemist signaalide põhjal. Signaali järgi tehakse tehing järgmise päeva hinnaga (signaal päeval i-1 → tehing päeval i).
     """Simuleerib kauplemist signaalide põhjal. Tehing tehakse signaalile järgneva päeva hinnaga.
    Tagastab (kapital, tehingud): kapital on portfelli väärtus iga päeva kohta,
    tehingud on sõnastike järjend võtmetega ost, ostuhind, myyk, myygihind, tulemus."""
    
    raha = algkapital #vaba raha
    aktsiad = 0 #aktsiate arv
    kapital = [algkapital] #kapitali jarjend päevast päeva
    tehingud = [] #järjend, mis sisaldab sõnastikku tehingute info kohta
    avatud = {} #vaba sõnastik, kuhu salvestada tehingu andmed
    for i in range(1, len(hinnad)): #tsükkel, mis käib läbi ajavahemiku, tuvastab signaali ning ostab/müüb aktsiad
        if signaalid[i-1] == 'buy' and raha > 0: #kui signaal on osta ja aktsaid ei omata, ostab programm kogu kapitali eest aktsiaid
            aktsiad = (raha * (1 - kulu) / hinnad[i])
            raha = 0
            avatud['ost'] = i #tehingu kuupäev salvestatakse 
            avatud['ostuhind'] = hinnad[i] #ostuhind salvestatakse
            
        elif signaalid[i-1] == 'sell' and aktsiad > 0: #kui signaal on müü ja omatakse aktsiaid, müüakse kõik aktsiad maha
            raha = aktsiad * hinnad[i] * (1 - kulu)
            aktsiad = 0
            avatud['myyk'] = i #müügikuupäev salvestatakse
            avatud['myygihind'] = hinnad[i] #müügihind salvestatakse
            tulemus = avatud['myygihind'] / avatud['ostuhind'] - 1 #arvutatakse tehingu tulemus ja samuti salvestatakse
            avatud['tulemus'] = tulemus
            tehingud.append(avatud) #lõplik tehing jäädvustatakse tehingute järjendisse
            avatud = {} #vaba sõnastik tehakse tühjaks uue tehingu jaoks
        
        kapital.append(raha + aktsiad * hinnad[i]) #pärast igat tsüklit leitakse hetkese kapitali väärtus päeva kohta ning salvestatakse 
    
    if avatud != {}: #juhuks kui perioodi lõppedes jääb tehing avatuks leitakse potentsiaalne tehingu tulemus ja lisatakse see sõnastikku
        avatud['myyk'] = None
        avatud['myygihind'] = hinnad[-1]
        avatud['tulemus'] = avatud['myygihind'] / avatud['ostuhind'] - 1
        tehingud.append(avatud)    
    return kapital, tehingud #funktsioon tagastab kapitali järjendi ja tehingute andmete sõnastiku

def buy_and_hold(hinnad, algkapital=1000, kulu=0.001, algus=0): #funktsioon, mis arvutab ostmise ja hoidmise strateegia tulemuse
    """Arvutab portfelli väärtuse iga päeva kohta, kui aktsia osteti päeval `algus` ja seda hoiti lõpuni.
    Enne ostupäeva on väärtus algkapital."""

    kapital = []
    aktsiad = algkapital / hinnad[algus] * (1 - kulu) #võimalik aktsiate ostmisarv
    for i in range(len(hinnad)): #tsükkel teeb aktsia väärtusest päevast päeva järjendi
        if i < algus: #kontrollib kas tsükkel on jõudnud fikseeritud alguspäevani
            kapital.append(algkapital) #kui tsükkel on päeva peal, mis on enne ostmispäeva, lisatakse järjendisse algkapitali summa
        else:
            kapital.append(aktsiad * hinnad[i]) #kui tsükkel on ostmispäevani jõudnud, arvutatakse päeva kapitali väärtus
    return kapital #tagastatakse päevast päeva kapitalide järjend

def tootlus(kapital): #arvutab perioodi(kapitali järjendist) tootlikuse
    """Arvutab perioodi tootluse kapitali järjendist. Tagastab nt 0.4 = +40%."""

    return kapital[-1] / kapital[0] - 1 #jagab viimase väärtuse ja esimese väärtuse, et leida kasvuprotsent

def suurim_langus(kapital): #arvutab perioodi suurima protsentuaalse languse
    """Leiab suurima languse senisest tipust. Tagastab negatiivse arvu (nt -0.2 = -20%) või 0."""
    
    tipp = 0
    langus = 0
    for i in kapital: #käib järjendi läbi
        if i > tipp: #omistab muutujale tipp viimase kõrgeima väärtuse
            tipp = i
        langus_tana = i / tipp - 1 #arvutab tol päeval toimunud languse protsendi võrreldes tipuga
        if langus_tana < langus: #kui langus tipust on perioodi siiamaani suurim, siis see salvestatakse 
            langus = langus_tana
    return langus #tagastatakse langusprotsent
