# client.py
import requests
from getpass import getpass

BASE_URL = "http://127.0.0.1:5000"

def registrar():
    print("\n=== Registro de usuario ===")
    usuario = input("Usuario: ")
    password = getpass("Contraseña: ")
    r = requests.post(f"{BASE_URL}/registro",
                      json={"usuario": usuario, "contraseña": password})
    print(f"[{r.status_code}] {r.text}")

def login():
    print("\n=== Login ===")
    usuario = input("Usuario: ")
    password = getpass("Contraseña: ")
    r = requests.post(f"{BASE_URL}/login",
                      json={"usuario": usuario, "contraseña": password})
    print(f"[{r.status_code}] {r.text}")

def ver_tareas():
    print("\n=== GET /tareas (HTML protegido) ===")
    usuario = input("Usuario: ")
    password = getpass("Contraseña: ")
    r = requests.get(f"{BASE_URL}/tareas", auth=(usuario, password))
    print(f"Status: {r.status_code}")
    print(r.text[:400] + ("..." if len(r.text) > 400 else ""))

def menu():
    while True:
        print("""
=== Cliente de Consola ===
1) Registrar usuario
2) Login (verificar credenciales)
3) Ver /tareas (HTML protegido)
0) Salir
""")
        op = input("Elegí una opción: ").strip()
        if op == "1":
            registrar()
        elif op == "2":
            login()
        elif op == "3":
            ver_tareas()
        elif op == "0":
            print("¡Chau!")
            break
        else:
            print("Opción inválida")

if __name__ == "__main__":
    menu()
