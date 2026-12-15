# Teema: Aktsiahinna analüüs liikuvate keskmiste abil
# Autorid: Norman Soodla, Karl Oskar Veidebaum
# Allikad: yfinance, pandas ja matplotlib dokumentatsioon; Claude (vt README)

from funktsioonid import backtest

hinnad = [10, 10, 10, 12, 12, 15, 15, 14, 14, 14]


def umbes(a, b, tapsus=0.01):
    """Kontrollib, kas kaks ujukomaarvu erinevad vähem kui `tapsus` võrra."""
    
    #Kontrollib, kas kaks ujukomaarvu on piisavalt lähedal
    return abs(a - b) < tapsus


def test_tavaline_tehing():
     """Testib backtest'i ühe ostu ja müügiga ilma tehingukuludeta."""
    
    signaalid = [None] * 10        # 10 korda None
    signaalid[2] = 'buy'
    signaalid[6] = 'sell'
    kapital, tehingud = backtest(hinnad, signaalid, kulu=0)

    assert len(kapital) == len(hinnad) #Kas kapitali kõver on hindadega sama pikk, ehk 10 elementi?
    assert umbes(kapital[5], 1250) #Kas ostu järel muutub kapital hinnaga kaasa?
    assert umbes(kapital[-1], 1166.67) #Kas lõppkapital on õige?
    assert len(tehingud) == 1 #Kas tehinguid on täpselt üks?
    assert tehingud[0]["ost"] == 3 #Kas ost ja müük toimuvad järgmisel päeval pärast signaali (2 → 3, 6 → 7)?
    assert tehingud[0]["myyk"] == 7
    assert umbes(tehingud[0]["tulemus"], 0.1667, 0.0001) #Kas tulemus on 14 / 12 − 1 = 0,1667? Täpsus on rangem (0.0001), sest arv on väike.


test_tavaline_tehing()
print("Kõik testid läbitud.")
