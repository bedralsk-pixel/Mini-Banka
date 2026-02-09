import mysql.connector
from tkinter import messagebox
import random
import tkinter as tk

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",      
        password="",     
        database="mini_banka"
    )

def registracia(meno, priezvisko, heslo):
    if not meno or not priezvisko or not heslo:
        messagebox.showwarning("Chyba:", "Vsetky polia musia byt vyplnene!")
        return
    
    nove_cislo_uctu = str(random.randint(1000000000, 9999999999))
    pociatocny_vklad = 0.0

    try:
        conn = get_db_connection()
        cursor = conn.cursor() 

        sql = "INSERT INTO ucty (prve_meno, druhe_meno, heslo, cislo_uctu, balance)" \
        " VALUES (%s, %s, %s, %s, %s)"
        values = (meno, priezvisko, heslo, nove_cislo_uctu, pociatocny_vklad)

        cursor.execute(sql, values)
        conn.commit()

        user_id = cursor.lastrowid

        messagebox.showinfo("Úspech", f"Účet vytvorený! \nČíslo účtu: {nove_cislo_uctu}")
        return get_user_by_id(user_id)

    except mysql.connector.Error as err:
        messagebox.showerror("Chyba databázy", f"nastala chyba: {err}")
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()


def prihlasenie(cislo_uctu, heslo):
    if not cislo_uctu or not heslo:
        messagebox.showwarning("Chyba", "Zadaj číslo úctu a heslo!")
        return
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        sql = "SELECT * FROM ucty WHERE cislo_uctu = %s AND heslo = %s"
        values = (cislo_uctu, heslo)
        cursor.execute(sql, values)

        user = cursor.fetchone()

        if user:
            messagebox.showinfo("Prihlásenie", f"Vitaj späť, {user['prve_meno']}!")
            return user
        else:
            messagebox.showerror("Chyba", "Nesprávne číslo účtu alebo heslo")
            return None
    except mysql.connector.Error as err:
        messagebox.showerror("Chyba", f"Chyba pripojenia: {err}")

    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()

def vklad(user_id, cislo_uctu, suma):
    if float(suma) <= 0:
        messagebox.showwarning("Chyba", "Suma musí byť vyššia ako 0!")
        return
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        sql = "UPDATE ucty SET balance = balance + %s WHERE cislo_uctu = %s"
        values = (float(suma), cislo_uctu)
        cursor.execute(sql, values)
        conn.commit()

        log_transakcia(user_id, 'vklad', float(suma))
        messagebox.showinfo("Úspech", f"Vklad {suma} € bol úspešný.")

    except mysql.connector.Error as err:
        messagebox.showerror("Chyba databázy", f"{err}")
    
    finally:
        cursor.close()
        conn.close()

def vyber(user_id, cislo_uctu, suma):
    suma = float(suma)
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT balance FROM ucty WHERE cislo_uctu = %s", (cislo_uctu,))
        ucet = cursor.fetchone()

        if ucet and ucet['balance'] >= suma:
            sql = "UPDATE ucty SET balance = balance - %s WHERE cislo_uctu = %s"
            values = (suma, cislo_uctu)
            cursor.execute(sql, values)
            conn.commit()

            log_transakcia(user_id, 'vyber', float(suma))
            messagebox.showinfo("Úspech", f"Výber {suma} € prebehol úspešne")

        else:
            messagebox.showwarning("Nedostatok finančných prostriedkov", "Nemáte dosť peňazí na účte!")

    except mysql.connector.Error as err:
        messagebox.showerror("Chyba", f"{err}")
    finally:
        cursor.close()
        conn.close()

def transakcia(user_id, odkial_cislo, kam_cislo, suma):
    suma = float(suma)
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT balance FROM ucty WHERE cislo_uctu = %s", (odkial_cislo,))
        odosielatel = cursor.fetchone()

        if not odosielatel or odosielatel['balance'] < suma:
            messagebox.showerror("Chyba", "Nedostatok peňazí alebo neplatný účet!")
            return
        
        cursor.execute("SELECT * FROM ucty WHERE cislo_uctu = %s", (kam_cislo,))
        prijimatel = cursor.fetchone()

        if not prijimatel:
            messagebox.showerror("Chyba", "Cieľový účet neexistuje!")
            return
        
        cursor.execute("UPDATE ucty SET balance = balance - %s WHERE cislo_uctu = %s", (suma, odkial_cislo))
        cursor.execute("UPDATE ucty SET balance = balance + %s WHERE cislo_uctu = %s", (suma, kam_cislo))

        conn.commit()

        log_transakcia(user_id, 'prevod', float(suma))
        messagebox.showinfo("Úspech", "Peniaze boli úspešne odoslané.")


    except mysql.connector.Error as err:
        messagebox.showerror("Chyba", f"{err}")
    
    finally:
        cursor.close()
        conn.close()

def get_user_by_id(user_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        sql = "SELECT * FROM ucty WHERE id = %s"
        cursor.execute(sql, (user_id,))
        user = cursor.fetchone()
        
        return user
    except mysql.connector.Error as err:
        print(f"Chyba pri načítaní údajov: {err}")
        return None
    
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()

def log_transakcia(user_id, typ, suma):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        sql = "INSERT INTO transakcie (id_pouzivateľa, typ, suma) VALUES (%s, %s, %s)"
        values = (user_id, typ, suma)
        cursor.execute(sql, values)
        conn.commit()
    except mysql.connector.Error as err:
        print(f"Chyba pri logovaní transakcie: {err}")
    finally:
        cursor.close()
        conn.close()


def get_historia(user_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        sql = "SELECT typ, suma, datum_cas FROM transakcie WHERE id_pouzivateľa = %s ORDER BY datum_cas DESC LIMIT 10"
        values = (user_id,)
        cursor.execute(sql, values)
        return cursor.fetchall()
    except mysql.connector.Error as err:
        print("Chyba:" f"{err}")
        return []
    finally:
        cursor.close()
        conn.close()