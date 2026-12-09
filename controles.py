import subprocess
from getpass import getpass
from netmiko import ConnectHandler

HOTE = "192.168.56.102"
NOM_ATTENDU = "routeur-client-01"
COMMUNAUTE = "labo"
DNS_ATTENDU = "1.1.1.1"

resultats = []


def controle(nom, ok, detail):
    resultats.append((nom, ok, detail))
    etat = "[OK]" if ok else "[KO]"
    print(etat + " " + nom + " : " + detail)


mot_de_passe = getpass("Mot de passe du routeur : ")

# 1. Ping
ping = subprocess.run(["ping", "-c", "2", "-W", "2", HOTE], capture_output=True, text=True)
controle("Ping", ping.returncode == 0, "le routeur répond" if ping.returncode == 0 else "pas de réponse")

# 2. SNMP : on lit le nom du routeur par SNMP
snmp = subprocess.run(["snmpget", "-v2c", "-c", COMMUNAUTE, "-Oqv", "-t", "2", "-r", "0", HOTE, "1.3.6.1.2.1.1.5.0"], capture_output=True, text=True)
nom_snmp = snmp.stdout.strip().strip('"')
controle("SNMP", nom_snmp == NOM_ATTENDU, "nom lu : " + (nom_snmp or "aucune réponse"))

# 3. SSH et contrôles de configuration
try:
    connexion = ConnectHandler(device_type="mikrotik_routeros", host=HOTE, username="admin", password=mot_de_passe)
    controle("SSH", True, "connexion réussie")
except Exception as erreur:
    connexion = None
    controle("SSH", False, "connexion impossible (" + type(erreur).__name__ + ")")

if connexion:
    nom = connexion.send_command_timing("/system identity print").replace("name:", "").strip()
    controle("Nom du routeur", nom == NOM_ATTENDU, nom)

    dns = connexion.send_command_timing("/ip dns print")
    controle("DNS configuré", DNS_ATTENDU in dns, "serveur attendu " + DNS_ATTENDU)

    interface = connexion.send_command_timing("/interface print terse where name=ether1 and running")
    controle("Interface ether1", "ether1" in interface, "en marche" if "ether1" in interface else "arrêtée ou absente")
    connexion.disconnect()

# Verdict
erreurs = [r for r in resultats if not r[1]]
print()
if erreurs:
    print("VERDICT : NON CONFORME (" + str(len(erreurs)) + " contrôle(s) en échec)")
else:
    print("VERDICT : CONFORME")
