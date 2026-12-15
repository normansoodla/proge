# Teema: Aktsiahinna analüüs liikuvate keskmiste abil
# Autorid: Norman Soodla, Karl Oskar Veidebaum
# Allikad: yfinance, pandas ja matplotlib dokumentatsioon; Claude (vt README)

from funktsioonid import laadi_andmed, liikuv_keskmine, signaalid, küsi_tähis, küsi_kuupäev, küsi_periood, küsi_perioodid, prindi_tulemused, joonista_graafik, backtest, buy_and_hold, küsi_kuupäevad

def main():
    """Küsib kasutajalt sisendid, laadib andmed, arvutab signaalid ja backtesti
    ning kuvab tulemused ja graafiku."""
   
    tähis = küsi_tähis() # Küsib kasutajalt aktsia tähist.
    algus, lõpp = küsi_kuupäevad() # Küsib kasutajalt algus- ja lõppkuupäeva.
    
    andmed = laadi_andmed(tähis, algus, lõpp) # Kutsub välja funktsiooni andemte allalaadimiseks.

    if andmed is None:
        return # Kui laadimine ebaõnnestus, lõpetab programmi töö.

    hinnad = andmed["Close"].squeeze().tolist() # Võtab tabelist sulgemishinnad ja teeb nendest järjendi.
    lühike_n, pikk_n = küsi_perioodid() # Küsib kasutajalt liikuvate keskmiste perioodid.

    if len(hinnad) <= pikk_n: #kontrollib kas andmed on korrektsed
        print("Liiga vähe andmeid. Vali pikem ajavahemik või lühem periood.")
        return
   
    lühike_keskmine = liikuv_keskmine(hinnad, lühike_n) # Arvutab lühiajalise liikuva keskmise.
    pikk_keskmine = liikuv_keskmine(hinnad, pikk_n) # Arvutab pikaajalise liikuva keskmise.

    tulemused = signaalid(pikk_keskmine, lühike_keskmine) # Arvutab signaalid lühikese ja pika liikuva keskmise põhjal.

    signaal_leitud = False
    for i in range(len(tulemused)): # Käib tulemused indeksi põhjal läbi
       kuupäev = andmed.index[i] # Võtab vastava kuupäeva
       signaal = tulemused[i] # Võtab vastava signaali
       if signaal == "buy": # Kontrollime, kas signaal on ostusignaal.
            print(f"{kuupäev.strftime('%Y-%m-%d')}: Osta") #strftime() vormindab kuupäeva.
            signaal_leitud = True # Märgib, et kuupäev leiti.
       elif signaal == "sell": # Kui ostusignaal polnud, kontrollime müügisignaali.
            print(f"{kuupäev.strftime('%Y-%m-%d')}: Müü") #strftime() vormindab kuupäeva.
            signaal_leitud = True # Märgib, et kuupäev leiti.

    if not signaal_leitud: # Kui signaali ei leitud, väljastab teate.
        print("Antud ajavahemikus signaale ei leitud.") # Kui signaale ei leitud, kuvab teate.

    kapital, tehingud = backtest(hinnad, tulemused) # Simuleerib kauplemist signaalide põhjal.
    kapital_bh = buy_and_hold(hinnad, algus=pikk_n - 1) # Arvutab võrdluseks buy-and-hold strateegia tulemuse.

    prindi_tulemused(tehingud, kapital, kapital_bh, andmed.index)
    joonista_graafik(andmed.index, hinnad, lühike_keskmine, pikk_keskmine, tulemused, kapital, kapital_bh) 
    
if __name__ == "__main__":
    main() # Käivitab programmi peamise funktsiooni 
