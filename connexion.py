from netmiko import ConnectHandler
from getpass import getpass

routeur = {
    "device_type": "mikrotik_routeros",
    "host": "192.168.56.102",
    "username": "admin",
    "password": getpass("Mot de passe du routeur : "),
}

connexion = ConnectHandler(**routeur)
print(connexion.send_command("/system identity print"))
print(connexion.send_command("/system resource print"))
connexion.disconnect()
