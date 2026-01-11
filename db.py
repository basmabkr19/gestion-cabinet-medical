# db.py
import sqlite3
from datetime import datetime

DB_NAME = "cabinet.db"

def connect():
    """Établit la connexion à la base de données et crée les tables si nécessaire."""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    
    # Table des docteurs (créée en premier pour les clés étrangères)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS docteurs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nom TEXT NOT NULL,
        specialite TEXT,
        localisation TEXT
    )
    """)
    
    # Table des patients
    cur.execute("""
    CREATE TABLE IF NOT EXISTS patients (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nom TEXT NOT NULL,
        prenom TEXT NOT NULL,
        age INTEGER,
        tel TEXT
    )
    """)
    
    # Table des observations
    cur.execute("""
    CREATE TABLE IF NOT EXISTS observations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER,
        description TEXT,
        date TEXT NOT NULL,
        FOREIGN KEY (patient_id) REFERENCES patients (id)
    )
    """)
    
    # Table des ordonnances
    cur.execute("""
    CREATE TABLE IF NOT EXISTS ordonnances (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER,
        docteur_id INTEGER,
        medicaments TEXT,
        date TEXT NOT NULL,
        FOREIGN KEY (patient_id) REFERENCES patients (id),
        FOREIGN KEY (docteur_id) REFERENCES docteurs (id)
    )
    """)
    
    # Table des rendez-vous
    cur.execute("""
    CREATE TABLE IF NOT EXISTS rendez_vous (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER,
        date TEXT NOT NULL,
        heure TEXT NOT NULL,
        FOREIGN KEY (patient_id) REFERENCES patients (id)
    )
    """)
    
    # Table des paiements
    cur.execute("""
    CREATE TABLE IF NOT EXISTS paiements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER,
        montant REAL,
        date TEXT NOT NULL,
        FOREIGN KEY (patient_id) REFERENCES patients (id)
    )
    """)
    
    conn.commit()
    return conn

def nettoyer_rendez_vous_expires():
    """Supprime les rendez-vous dont la date est passée."""
    conn = connect()
    cur = conn.cursor()
    date_actuelle = datetime.now().strftime("%Y-%m-%d")
    cur.execute("DELETE FROM rendez_vous WHERE date < ?", (date_actuelle,))
    conn.commit()
    conn.close()