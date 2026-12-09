from netmiko import ConnectHandler
from getpass import getpass

routeur = {
    "device_type": "mikrotik_routeros",
    "host": "192.168.56.102",
    "username": "admin",
    "password": getpass("Mot de passe du routeur : "),
}

# 1. Lecture de la configuration de reference
with open("profils/mikrotik_client.txt") as fichier:
    commandes = [l.strip() for l in fichier if l.strip() and not l.startswith("#")]

# 2. Envoi des commandes au routeur
connexion = ConnectHandler(**routeur)
for commande in commandes:
    print("> " + commande)
    sortie = connexion.send_command_timing(commande)
    if sortie.strip():
        print(sortie)
connexion.disconnect()

# 3. Verification : on se reconnecte et on relit la configuration
connexion = ConnectHandler(**routeur)
print("--- Verification ---")
print(connexion.send_command_timing("/system identity print"))
print(connexion.send_command_timing("/snmp print"))
print(connexion.send_command_timing("/ip dns print"))
connexion.disconnect()
