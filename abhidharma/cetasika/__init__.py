COMMON = ("phassa", "vedana", "sanna", "cetana", "ekaggata", "jivitindriya", "manasikara")
UNWHOLESOME = ("moha", "ahirika", "anottappa", "uddhacca", "lobha", "ditthi", "mana",
               "dosa", "issa", "macchariya", "kukkucca", "thina", "middha", "vicikiccha")
BEAUTIFUL_COMMON = ("saddha", "sati", "hiri", "ottappa", "alobha", "adosa", "tatramajjhattata")
def groups():
    return {"universal": COMMON, "unwholesome": UNWHOLESOME, "beautiful_core": BEAUTIFUL_COMMON}
