import funkcie
import tkinter as tk
from tkinter import messagebox



def vymaz_okno(root):
    for widget in root.winfo_children():
        widget.destroy()

def zobraz_uvod(root):
    vymaz_okno(root)
    tk.Label(root, text="Vitajte v Mini Banke", font=("Arial", 18)).pack(pady=20)       

    tk.Button(root, text="Prihlásenie", width=20, command=lambda: zobraz_prihlasenie(root)).pack(pady=10)
    tk.Button(root, text="Registrácia", width=20, command=lambda: zobraz_registraciu(root)).pack(pady=10)

def zobraz_registraciu(root):
    vymaz_okno(root)
    tk.Label(root, text="Registrácia nového účtu", font=("Arial", 14)).pack(pady=10)
    
    tk.Label(root, text="Meno:").pack()
    entry_meno = tk.Entry(root)
    entry_meno.pack()

    tk.Label(root, text="Priezvisko:").pack()
    entry_priezvisko = tk.Entry(root)
    entry_priezvisko.pack()

    tk.Label(root, text="Heslo:").pack()
    entry_heslo = tk.Entry(root, show="*")
    entry_heslo.pack()

    def spracuj_registraciu():
        
        meno = entry_meno.get()
        priezvisko = entry_priezvisko.get()
        heslo = entry_heslo.get()
           
        novy_user = funkcie.registracia(meno, priezvisko, heslo)
        
        
        if novy_user:
            zobraz_ucet(root, novy_user)
        
        else:
            print("DEBUG: Registracia nevratila ziadne data")

    tk.Button(root, text="Vytvoriť účet", command=spracuj_registraciu).pack(pady=20)

    tk.Button(root, text="Späť", command=lambda: zobraz_uvod(root)).pack()

def zobraz_prihlasenie(root):
    vymaz_okno(root)
    tk.Label(root, text="Prihlásenie", font=("Arial", 14)).pack(pady=10)

    tk.Label(root, text="Číslo účtu:").pack()
    entry_cislo = tk.Entry(root)
    entry_cislo.pack()

    tk.Label(root, text="Heslo:").pack()
    entry_heslo = tk.Entry(root, show="*")
    entry_heslo.pack()

    def spracuj_prihlasenie():
        user = funkcie.prihlasenie(entry_cislo.get(), entry_heslo.get())

        if user:
            zobraz_ucet(root, user)

    tk.Button(root, text="Prihlásiť sa", command=spracuj_prihlasenie).pack(pady=20)

    tk.Button(root, text="Späť", command=lambda: zobraz_uvod(root)).pack()


def zobraz_vklad(root, user):
    vymaz_okno(root)
    tk.Label(root, text="Suma na vklad:").pack(pady=10)
    entry_suma = tk.Entry(root)
    entry_suma.pack()

    def potvrd_vklad():
        funkcie.vklad(user['id'], user['cislo_uctu'], entry_suma.get())
        
        akt_user = funkcie.get_user_by_id(user['id'])
        zobraz_ucet(root, akt_user)
    
    tk.Button(root, text="Potvrdiť vklad", command=potvrd_vklad).pack(pady=10)
    tk.Button(root, text="Späť", command=lambda: zobraz_ucet(root, user)).pack()

def zobraz_vyber(root, user):
    vymaz_okno(root)
    tk.Label(root, text="Suma na výber:", font=("Arial", 12)).pack(pady=10)

    entry_suma = tk.Entry(root)
    entry_suma.pack()

    def potvrd_vyber():
        suma = entry_suma.get()
        funkcie.vyber(user['id'], user['cislo_uctu'], entry_suma.get())

        akt_user = funkcie.get_user_by_id(user['id'])
        zobraz_ucet(root, akt_user)

    tk.Button(root, text="Potvrdiť výber", command=potvrd_vyber).pack(pady=10)
    tk.Button(root, text="Späť", command=lambda: zobraz_ucet(root, user)).pack()



def zobraz_transakciu(root, user):
    vymaz_okno(root)
    
    tk.Label(root, text="Číslo účtu príjemcu:", font=("Arial", 11)).pack(pady=5)
    entry_kam = tk.Entry(root)
    entry_kam.pack()

    tk.Label(root, text="Suma na prevod:", font=("Arial", 11)).pack(pady=5)
    entry_suma = tk.Entry(root)
    entry_suma.pack()

    def potvrd_transakciu():
        kam = entry_kam.get()
        suma = entry_suma.get()

        funkcie.transakcia(user['id'], user['cislo_uctu'], entry_kam.get(), entry_suma.get())

        akt_user = funkcie.get_user_by_id(user['id'])
        zobraz_ucet(root, akt_user)

    tk.Button(root, text="Odoslať peniaze", command=potvrd_transakciu).pack(pady=10)
    tk.Button(root, text="Späť", command=lambda: zobraz_ucet(root, user)).pack()



def zobraz_ucet(root, user):
    vymaz_okno(root)

    tk.Label(root, text=f"{user['prve_meno']} {user['druhe_meno']}", font=("Arial", 12, "bold")).pack(anchor="w", padx=10)
    tk.Label(root, text=f"Číslo účtu: {user['cislo_uctu']}", font=("Arial", 12)).pack(anchor="w", padx=10)
    tk.Label(root, text=f"Zostatok: {user['balance']} €", font=("Arial", 14, "bold"), fg="green").pack(anchor="w", padx=10, pady=(0,20))
    
    tk.Button(root, text="Vklad", width=20, command=lambda: zobraz_vklad(root, user)).pack(pady=5)
    tk.Button(root, text="Výber", width=20, command=lambda: zobraz_vyber(root, user)).pack(pady=5)
    tk.Button(root, text="Transakcia", width=20, command=lambda: zobraz_transakciu(root, user)).pack(pady=5)
    tk.Button(root, text="História transakcií", width=20, command=lambda: zobraz_historiu(root, user)).pack(pady=5)
    

    tk.Button(root, text="Odhlásiť sa", command=lambda: zobraz_uvod(root)).pack(pady=20)


def zobraz_historiu(root, user):
    vymaz_okno(root)
    tk.Label(root, text="História transakcií", font=("Arial", 14, "bold")).pack(pady=10)
    
    historia = funkcie.get_historia(user['id'])

    if not historia:
        tk.Label(root, text="Zatiaľ žiadne transakcie.").pack()
    else:
        for t in historia:
            farba = "green" if t['typ'] == 'vklad' else "red"
            text = f"{t['datum_cas']} | {t['typ'].upper()}: {t['suma']} €"
            tk.Label(root, text=text, fg=farba, font=("Courier", 10)).pack(anchor="w", padx=20)

    tk.Button(root, text="Späť", command=lambda: zobraz_ucet(root, user)).pack(pady=20)


