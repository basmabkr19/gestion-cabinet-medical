# cabinet.py
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
import db
import os

class CabinetApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Cabinet Médical PRO")
        self.root.geometry("1100x700")

        # S'assurer qu'un docteur existe pour les ordonnances
        self.verifier_ajouter_docteur_par_defaut()

        # Créer le système d'onglets
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # Créer les onglets
        self.tab_patients = ttk.Frame(self.notebook)
        self.tab_rendez_vous = ttk.Frame(self.notebook)
        self.tab_ordonnances = ttk.Frame(self.notebook)
        self.tab_docteurs = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_patients, text="Gestion des Patients")
        self.notebook.add(self.tab_rendez_vous, text="Gestion des Rendez-vous")
        self.notebook.add(self.tab_ordonnances, text="Créer une Ordonnance")
        self.notebook.add(self.tab_docteurs, text="Gestion des Docteurs")

        # Initialiser le contenu de chaque onglet
        self.setup_patients_tab()
        self.setup_rendez_vous_tab()
        self.setup_ordonnances_tab()
        self.setup_docteurs_tab()

    def verifier_ajouter_docteur_par_defaut(self):
        """Vérifie si un docteur existe, sinon en ajoute un par défaut."""
        conn = db.connect()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM docteurs")
        count = cur.fetchone()[0]
        if count == 0:
            cur.execute("INSERT INTO docteurs (nom, specialite, localisation) VALUES (?, ?, ?)",
                        ("Docteur Par Défaut", "Médecine Générale", "Cabinet Principal"))
            conn.commit()
        conn.close()

    # --- ONGLET PATIENTS ---
    def setup_patients_tab(self):
        """Configure l'onglet de gestion des patients."""
        frame = ttk.Frame(self.tab_patients)
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Frame pour les boutons
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill="x", pady=5)
        ttk.Button(btn_frame, text="➕ Ajouter", command=self.ajout_patient_dialog).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="🔄 Actualiser", command=self.refresh_patients_tree).pack(side="left", padx=5)

        # Tableau des patients
        self.tree_patients = ttk.Treeview(frame, columns=("ID", "Nom", "Prénom", "Âge", "Téléphone"), show="headings")
        for col in self.tree_patients["columns"]:
            self.tree_patients.heading(col, text=col)
            self.tree_patients.column(col, width=150)
        self.tree_patients.pack(fill="both", expand=True, pady=5)

        # Frame pour les actions
        action_frame = ttk.Frame(frame)
        action_frame.pack(fill="x", pady=5)
        ttk.Button(action_frame, text="Consulter", command=self.consulter_patient_dialog).pack(side="left", padx=5)
        ttk.Button(action_frame, text="Mise à jour", command=self.maj_patient_dialog).pack(side="left", padx=5)
        ttk.Button(action_frame, text="Supprimer", command=self.supprimer_patient).pack(side="left", padx=5)
        
        self.refresh_patients_tree()

    def refresh_patients_tree(self):
        """Met à jour la liste des patients."""
        for i in self.tree_patients.get_children():
            self.tree_patients.delete(i)
        conn = db.connect()
        cur = conn.cursor()
        cur.execute("SELECT * FROM patients ORDER BY nom, prenom")
        for row in cur.fetchall():
            self.tree_patients.insert("", "end", values=row)
        conn.close()

    def get_selected_patient_id(self):
        """Récupère l'ID du patient sélectionné."""
        selected = self.tree_patients.selection()
        if not selected:
            messagebox.showerror("Erreur", "Veuillez sélectionner un patient.")
            return None
        return self.tree_patients.item(selected[0])['values'][0]

    def ajout_patient_dialog(self):
        """Ouvre la fenêtre d'ajout de patient."""
        dialog = tk.Toplevel(self.root)
        dialog.title("Ajouter un Patient")
        dialog.geometry("400x300")
        dialog.transient(self.root)
        dialog.grab_set()

        fields = {}
        labels = ["Nom", "Prénom", "Âge", "Téléphone"]
        for i, label in enumerate(labels):
            ttk.Label(dialog, text=label + ":").grid(row=i, column=0, padx=10, pady=5, sticky="w")
            entry = ttk.Entry(dialog, width=30)
            entry.grid(row=i, column=1, padx=10, pady=5)
            fields[label.lower()] = entry

        def save():
            if not fields['nom'].get() or not fields['prénom'].get():
                messagebox.showerror("Erreur", "Le nom et le prénom sont obligatoires.", parent=dialog)
                return
            conn = db.connect()
            cur = conn.cursor()
            cur.execute("INSERT INTO patients(nom, prenom, age, tel) VALUES (?, ?, ?, ?)",
                        (fields['nom'].get(), fields['prénom'].get(), fields['âge'].get(), fields['téléphone'].get()))
            conn.commit()
            conn.close()
            messagebox.showinfo("Succès", "Patient ajouté.", parent=dialog)
            self.refresh_patients_tree()
            self.setup_ordonnances_tab() # Mettre à jour la liste dans l'onglet ordonnances
            dialog.destroy()

        ttk.Button(dialog, text="Enregistrer", command=save).grid(row=len(labels), column=0, columnspan=2, pady=20)

    def maj_patient_dialog(self):
        """Ouvre la fenêtre de mise à jour de patient."""
        patient_id = self.get_selected_patient_id()
        if not patient_id: return

        conn = db.connect()
        cur = conn.cursor()
        cur.execute("SELECT * FROM patients WHERE id=?", (patient_id,))
        patient_data = cur.fetchone()
        conn.close()

        dialog = tk.Toplevel(self.root)
        dialog.title("Mettre à jour un Patient")
        dialog.geometry("400x300")
        dialog.transient(self.root)
        dialog.grab_set()

        fields = {}
        labels = ["Nom", "Prénom", "Âge", "Téléphone"]
        for i, label in enumerate(labels):
            ttk.Label(dialog, text=label + ":").grid(row=i, column=0, padx=10, pady=5, sticky="w")
            entry = ttk.Entry(dialog, width=30)
            entry.grid(row=i, column=1, padx=10, pady=5)
            entry.insert(0, str(patient_data[i+1] if patient_data[i+1] is not None else ""))
            fields[label.lower()] = entry

        def save():
            if not fields['nom'].get() or not fields['prénom'].get():
                messagebox.showerror("Erreur", "Le nom et le prénom sont obligatoires.", parent=dialog)
                return
            conn = db.connect()
            cur = conn.cursor()
            cur.execute("UPDATE patients SET nom=?, prenom=?, age=?, tel=? WHERE id=?",
                        (fields['nom'].get(), fields['prénom'].get(), fields['âge'].get(), fields['téléphone'].get(), patient_id))
            conn.commit()
            conn.close()
            messagebox.showinfo("Succès", "Patient mis à jour.", parent=dialog)
            self.refresh_patients_tree()
            self.setup_ordonnances_tab() # Mettre à jour la liste dans l'onglet ordonnances
            dialog.destroy()

        ttk.Button(dialog, text="Enregistrer", command=save).grid(row=len(labels), column=0, columnspan=2, pady=20)

    def supprimer_patient(self):
        """Supprime le patient sélectionné."""
        patient_id = self.get_selected_patient_id()
        if not patient_id: return
        
        if messagebox.askyesno("Confirmation", "Êtes-vous sûr de vouloir supprimer ce patient et toutes ses données associées ?"):
            conn = db.connect()
            cur = conn.cursor()
            cur.execute("DELETE FROM paiements WHERE patient_id=?", (patient_id,))
            cur.execute("DELETE FROM ordonnances WHERE patient_id=?", (patient_id,))
            cur.execute("DELETE FROM observations WHERE patient_id=?", (patient_id,))
            cur.execute("DELETE FROM rendez_vous WHERE patient_id=?", (patient_id,))
            cur.execute("DELETE FROM patients WHERE id=?", (patient_id,))
            conn.commit()
            conn.close()
            messagebox.showinfo("Succès", "Patient supprimé.")
            self.refresh_patients_tree()
            self.setup_ordonnances_tab() # Mettre à jour la liste dans l'onglet ordonnances

    # --- MODIFIÉ : Fonction de consultation des patients ---
    def consulter_patient_dialog(self):
        """Affiche les détails complets d'un patient et permet d'ajouter des observations."""
        patient_id = self.get_selected_patient_id()
        if not patient_id: return

        conn = db.connect()
        cur = conn.cursor()
        cur.execute("SELECT * FROM patients WHERE id=?", (patient_id,))
        patient = cur.fetchone()

        dialog = tk.Toplevel(self.root)
        dialog.title(f"Fiche Patient : {patient[1]} {patient[2]}")
        dialog.geometry("700x600")
        dialog.transient(self.root)

        # --- Frame pour les informations générales et le bouton d'ajout ---
        top_frame = ttk.Frame(dialog)
        top_frame.pack(fill="x", padx=10, pady=5)
        
        info_frame = ttk.LabelFrame(top_frame, text="Informations Générales", padding=10)
        info_frame.pack(side="left", fill="x", expand=True, padx=(0, 10))
        ttk.Label(info_frame, text=f"Âge: {patient[3] or 'N/A'} | Téléphone: {patient[4] or 'N/A'}").pack()

        # Bouton pour ajouter une observation
        ttk.Button(top_frame, text="➕ Ajouter Observation", command=lambda: self.ajout_observation_dialog(patient_id, dialog)).pack(side="right", pady=10)

        # --- Frame pour les observations ---
        obs_frame = ttk.LabelFrame(dialog, text="Observations", padding=10)
        obs_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Créer un widget Text pour afficher les observations avec une barre de défilement
        obs_text = tk.Text(obs_frame, wrap="word", state="disabled")
        obs_scroll = ttk.Scrollbar(obs_frame, orient="vertical", command=obs_text.yview)
        obs_text.configure(yscrollcommand=obs_scroll.set)
        
        obs_text.pack(side="left", fill="both", expand=True)
        obs_scroll.pack(side="right", fill="y")
        
        # Utiliser la nouvelle fonction pour rafraîchir les observations
        self.refresh_observations_in_dialog(patient_id, obs_text)

        # --- Frame pour les ordonnances ---
        ords_frame = ttk.LabelFrame(dialog, text="Ordonnances", padding=10)
        ords_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        ords_text = tk.Text(ords_frame, wrap="word", state="disabled", height=8)
        ords_scroll = ttk.Scrollbar(ords_frame, orient="vertical", command=ords_text.yview)
        ords_text.configure(yscrollcommand=ords_scroll.set)
        
        ords_text.pack(side="left", fill="both", expand=True)
        ords_scroll.pack(side="right", fill="y")

        cur.execute("SELECT o.medicaments, o.date, d.nom, d.specialite FROM ordonnances o JOIN docteurs d ON o.docteur_id = d.id WHERE o.patient_id=? ORDER BY o.date DESC", (patient_id,))
        ords = cur.fetchall()
        if ords:
            for o in ords:
                ords_text.config(state="normal")
                ords_text.insert(tk.END, f"- {o[1]} par Dr. {o[2]} ({o[3]})\n")
                ords_text.insert(tk.END, f"  Médicaments: {o[0]}\n\n")
                ords_text.config(state="disabled")
        else:
            ords_text.config(state="normal")
            ords_text.insert(tk.END, "Aucune ordonnance enregistrée.")
            ords_text.config(state="disabled")
        
        conn.close()

    # --- NOUVEAU : Fonction pour ajouter une observation ---
    def ajout_observation_dialog(self, patient_id, parent_dialog):
        """Ouvre une fenêtre pour ajouter une observation à un patient."""
        dialog = tk.Toplevel(parent_dialog)
        dialog.title("Ajouter une Observation")
        dialog.geometry("500x300")
        dialog.transient(self.root)
        dialog.grab_set()

        ttk.Label(dialog, text="Description de l'observation:").pack(pady=10)
        
        obs_text = tk.Text(dialog, height=10, width=60)
        obs_text.pack(padx=10, pady=5, fill="both", expand=True)

        def save():
            description = obs_text.get("1.0", "end-1c")
            if not description:
                messagebox.showerror("Erreur", "La description ne peut pas être vide.", parent=dialog)
                return
            
            date_obs = date.today().strftime("%Y-%m-%d")
            conn = db.connect()
            cur = conn.cursor()
            cur.execute("INSERT INTO observations(patient_id, description, date) VALUES (?, ?, ?)",
                        (patient_id, description, date_obs))
            conn.commit()
            conn.close()
            
            messagebox.showinfo("Succès", "Observation ajoutée.", parent=dialog)
            dialog.destroy()
            # Rafraîchir la liste des observations dans la fenêtre parente
            self.refresh_observations_in_dialog(patient_id, parent_dialog.children['!frame'].children['!labelframe2'].children['!text'])

        ttk.Button(dialog, text="Enregistrer", command=save).pack(pady=10)

    # --- NOUVEAU : Fonction pour rafraîchir les observations dans le dialogue de consultation ---
    def refresh_observations_in_dialog(self, patient_id, obs_text_widget):
        """Efface et recharge les observations dans un widget Text donné."""
        obs_text_widget.config(state="normal")
        obs_text_widget.delete("1.0", tk.END)
        
        conn = db.connect()
        cur = conn.cursor()
        cur.execute("SELECT description, date FROM observations WHERE patient_id=? ORDER BY date DESC", (patient_id,))
        obs = cur.fetchall()
        conn.close()

        if obs:
            for o in obs:
                obs_text_widget.insert(tk.END, f"- {o[1]}: {o[0]}\n\n")
        else:
            obs_text_widget.insert(tk.END, "Aucune observation enregistrée.")
        
        obs_text_widget.config(state="disabled")


    # --- ONGLET RENDEZ-VOUS ---
    def setup_rendez_vous_tab(self):
        """Configure l'onglet de gestion des rendez-vous."""
        frame = ttk.Frame(self.tab_rendez_vous)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill="x", pady=5)
        ttk.Button(btn_frame, text="➕ Ajouter", command=self.ajout_rdv_dialog).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="🔄 Actualiser", command=self.refresh_rdv_tree).pack(side="left", padx=5)

        self.tree_rdv = ttk.Treeview(frame, columns=("ID", "Patient", "Date", "Heure"), show="headings")
        self.tree_rdv.heading("ID", text="ID")
        self.tree_rdv.heading("Patient", text="Patient")
        self.tree_rdv.heading("Date", text="Date")
        self.tree_rdv.heading("Heure", text="Heure")
        self.tree_rdv.column("ID", width=50)
        self.tree_rdv.column("Patient", width=250)
        self.tree_rdv.column("Date", width=150)
        self.tree_rdv.column("Heure", width=150)
        self.tree_rdv.pack(fill="both", expand=True, pady=5)

        action_frame = ttk.Frame(frame)
        action_frame.pack(fill="x", pady=5)
        ttk.Button(action_frame, text="Supprimer", command=self.supprimer_rdv).pack(side="left", padx=5)

        self.refresh_rdv_tree()

    def refresh_rdv_tree(self):
        """Met à jour la liste des rendez-vous après avoir nettoyé les anciens."""
        db.nettoyer_rendez_vous_expires()
        for i in self.tree_rdv.get_children():
            self.tree_rdv.delete(i)
        conn = db.connect()
        cur = conn.cursor()
        cur.execute("SELECT r.id, p.nom || ' ' || p.prenom, r.date, r.heure FROM rendez_vous r JOIN patients p ON r.patient_id = p.id ORDER BY r.date, r.heure")
        for row in cur.fetchall():
            self.tree_rdv.insert("", "end", values=row)
        conn.close()

    def get_selected_rdv_id(self):
        """Récupère l'ID du rendez-vous sélectionné."""
        selected = self.tree_rdv.selection()
        if not selected:
            messagebox.showerror("Erreur", "Veuillez sélectionner un rendez-vous.")
            return None
        return self.tree_rdv.item(selected[0])['values'][0]

    def ajout_rdv_dialog(self):
        """Ouvre la fenêtre d'ajout de rendez-vous."""
        dialog = tk.Toplevel(self.root)
        dialog.title("Ajouter un Rendez-vous")
        dialog.geometry("400x250")
        dialog.transient(self.root)
        dialog.grab_set()

        conn = db.connect()
        cur = conn.cursor()
        cur.execute("SELECT id, nom, prenom FROM patients ORDER BY nom, prenom")
        patients_list = cur.fetchall()
        conn.close()

        ttk.Label(dialog, text="Patient:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        patient_var = tk.StringVar()
        patient_combo = ttk.Combobox(dialog, textvariable=patient_var, state="readonly", width=30)
        patient_combo['values'] = [f"{p[1]} {p[2]} (ID: {p[0]})" for p in patients_list]
        patient_combo.grid(row=0, column=1, padx=10, pady=10)

        ttk.Label(dialog, text="Date (AAAA-MM-JJ):").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        date_entry = ttk.Entry(dialog, width=32)
        date_entry.grid(row=1, column=1, padx=10, pady=10)
        date_entry.insert(0, date.today().strftime("%Y-%m-%d"))

        ttk.Label(dialog, text="Heure (HH:MM):").grid(row=2, column=0, padx=10, pady=10, sticky="w")
        heure_entry = ttk.Entry(dialog, width=32)
        heure_entry.grid(row=2, column=1, padx=10, pady=10)

        def save():
            if not patient_var.get() or not date_entry.get() or not heure_entry.get():
                messagebox.showerror("Erreur", "Tous les champs sont obligatoires.", parent=dialog)
                return
            patient_id = int(patient_var.get().split("(ID: ")[1].split(")")[0])
            conn = db.connect()
            cur = conn.cursor()
            cur.execute("INSERT INTO rendez_vous(patient_id, date, heure) VALUES (?, ?, ?)",
                        (patient_id, date_entry.get(), heure_entry.get()))
            conn.commit()
            conn.close()
            messagebox.showinfo("Succès", "Rendez-vous ajouté.", parent=dialog)
            self.refresh_rdv_tree()
            dialog.destroy()

        ttk.Button(dialog, text="Enregistrer", command=save).grid(row=3, column=0, columnspan=2, pady=20)

    def supprimer_rdv(self):
        """Supprime le rendez-vous sélectionné."""
        rdv_id = self.get_selected_rdv_id()
        if not rdv_id: return
        
        if messagebox.askyesno("Confirmation", "Êtes-vous sûr de vouloir supprimer ce rendez-vous ?"):
            conn = db.connect()
            cur = conn.cursor()
            cur.execute("DELETE FROM rendez_vous WHERE id=?", (rdv_id,))
            conn.commit()
            conn.close()
            messagebox.showinfo("Succès", "Rendez-vous supprimé.")
            self.refresh_rdv_tree()

    # --- ONGLET ORDONNANCES ---
    def setup_ordonnances_tab(self):
        """Configure l'onglet de création d'ordonnances."""
        frame = ttk.Frame(self.tab_ordonnances)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        ttk.Label(frame, text="Créer une nouvelle ordonnance", font=("Arial", 16, "bold")).pack(pady=20)

        conn = db.connect()
        cur = conn.cursor()
        cur.execute("SELECT id, nom, prenom FROM patients ORDER BY nom, prenom")
        patients_list = cur.fetchall()
        cur.execute("SELECT id, nom, specialite FROM docteurs ORDER BY nom")
        docteurs_list = cur.fetchall()
        conn.close()

        # Formulaire
        form_frame = ttk.LabelFrame(frame, text="Détails de l'ordonnance", padding=20)
        form_frame.pack(fill="both", expand=True, padx=20, pady=10)

        ttk.Label(form_frame, text="Patient:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.ord_patient_var = tk.StringVar()
        patient_combo = ttk.Combobox(form_frame, textvariable=self.ord_patient_var, state="readonly", width=50)
        patient_combo['values'] = [f"{p[1]} {p[2]} (ID: {p[0]})" for p in patients_list]
        patient_combo.grid(row=0, column=1, padx=10, pady=10, sticky="ew")

        ttk.Label(form_frame, text="Docteur:").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        self.ord_docteur_var = tk.StringVar()
        docteur_combo = ttk.Combobox(form_frame, textvariable=self.ord_docteur_var, state="readonly", width=50)
        docteur_combo['values'] = [f"{d[1]} ({d[2]}) (ID: {d[0]})" for d in docteurs_list]
        docteur_combo.grid(row=1, column=1, padx=10, pady=10, sticky="ew")

        ttk.Label(form_frame, text="Médicaments:").grid(row=2, column=0, padx=10, pady=10, sticky="nw")
        self.ord_medicaments_text = tk.Text(form_frame, height=15, width=60)
        self.ord_medicaments_text.grid(row=2, column=1, padx=10, pady=10, sticky="nsew")
        
        form_frame.columnconfigure(1, weight=1)
        form_frame.rowconfigure(2, weight=1)

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill="x", padx=20, pady=10)
        ttk.Button(btn_frame, text="💾 Sauvegarder et Imprimer", command=self.save_and_print_ordonnance).pack(side="right", padx=5)

    def save_and_print_ordonnance(self):
        """Sauvegarde l'ordonnance en BDD et l'imprime dans un fichier avec gestion des erreurs."""
        try:
            # 1. Validation des champs
            if not self.ord_patient_var.get() or not self.ord_docteur_var.get() or not self.ord_medicaments_text.get("1.0", "end-1c"):
                messagebox.showerror("Erreur", "Veuillez remplir tous les champs de l'ordonnance (Patient, Docteur, Médicaments).")
                return

            # 2. Extraction des ID et des données
            patient_str = self.ord_patient_var.get()
            docteur_str = self.ord_docteur_var.get()
            
            patient_id = int(patient_str.split("(ID: ")[1].split(")")[0])
            patient_name = " ".join(patient_str.split(" (ID:")[0].split())

            docteur_id = int(docteur_str.split("(ID: ")[1].split(")")[0])
            docteur_name = " ".join(docteur_str.split(" (ID:")[0].split())
            
            medicaments = self.ord_medicaments_text.get("1.0", "end-1c")
            date_ord = date.today().strftime("%Y-%m-%d")

            # 3. Sauvegarde en base de données
            conn = db.connect()
            cur = conn.cursor()
            cur.execute("INSERT INTO ordonnances(patient_id, docteur_id, medicaments, date) VALUES (?, ?, ?, ?)",
                        (patient_id, docteur_id, medicaments, date_ord))
            conn.commit()
            conn.close()
            
            # 4. Impression dans un fichier
            self.imprimer_ordonnance_fichier(patient_id, patient_name, docteur_id, docteur_name, medicaments, date_ord)
            
            # 5. Vider le formulaire et afficher le succès
            self.ord_patient_var.set('')
            self.ord_docteur_var.set('')
            self.ord_medicaments_text.delete("1.0", "end")
            
            messagebox.showinfo("Succès", "L'ordonnance a été créée et le fichier a été généré avec succès.")

        except ValueError:
            messagebox.showerror("Erreur de Données", "Impossible de lire l'ID du patient ou du docteur. Assurez-vous de bien les sélectionner dans la liste déroulante.")
        except Exception as e:
            # Affiche une erreur pour tout autre problème imprévu
            print(f"Erreur critique lors de la sauvegarde de l'ordonnance : {e}") # Utile pour le débogage
            messagebox.showerror("Erreur Critique", f"Une erreur inattendue est survenue : {e}")

    def imprimer_ordonnance_fichier(self, patient_id, patient_name, docteur_id, docteur_name, medicaments, date_ord):
        """Génère un fichier .txt pour l'ordonnance."""
        try:
            # Récupérer les détails complets du docteur pour l'impression
            conn = db.connect()
            cur = conn.cursor()
            cur.execute("SELECT specialite, localisation FROM docteurs WHERE id=?", (docteur_id,))
            docteur_details = cur.fetchone()
            conn.close()

            specialite = docteur_details[0] if docteur_details else "Spécialité non spécifiée"
            localisation = docteur_details[1] if docteur_details else "Localisation non spécifiée"

            # Créer un nom de fichier sécurisé (sans caractères spéciaux)
            safe_patient_name = "".join(c for c in patient_name if c.isalnum() or c in (' ', '_')).rstrip()
            filename = f"Ordonnance_{safe_patient_name}_{date_ord.replace('-', '_')}.txt"
            
            with open(filename, "w", encoding="utf-8") as file:
                file.write("┌" + "─" * 58 + "┐\n")
                file.write("│" + " " * 18 + "CABINET MÉDICAL PRO" + " " * 18 + "│\n")
                file.write("└" + "─" * 58 + "┘\n\n")
                
                file.write(f"Dr. {docteur_name}\n")
                file.write(f"{specialite}\n")
                file.write(f"Cabinet: {localisation}\n\n")
                
                file.write("─" * 60 + "\n")
                file.write("PATIENT\n")
                file.write("─" * 60 + "\n")
                file.write(f"Nom: {patient_name}\n")
                file.write(f"Date: {date_ord}\n\n")

                file.write("─" * 60 + "\n")
                file.write("ORDONNANCE\n")
                file.write("─" * 60 + "\n")
                file.write(medicaments)
                file.write("\n\n")
                
                file.write("─" * 60 + "\n")
                file.write("Signature et cachet du médecin\n")

            messagebox.showinfo("Impression Réussie", f"L'ordonnance a été enregistrée dans le fichier :\n{os.path.abspath(filename)}")

        except IOError as e:
            messagebox.showerror("Erreur de Fichier", f"Impossible d'écrire le fichier de l'ordonnance. Vérifiez les permissions.\nDétails : {e}")
        except Exception as e:
            messagebox.showerror("Erreur d'Impression", f"Une erreur est survenue lors de la génération du fichier : {e}")

    # --- ONGLET DOCTEURS ---
    def setup_docteurs_tab(self):
        """Configure l'onglet de gestion des docteurs."""
        frame = ttk.Frame(self.tab_docteurs)
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill="x", pady=5)
        ttk.Button(btn_frame, text="➕ Ajouter", command=self.ajout_docteur_dialog).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="🔄 Actualiser", command=self.refresh_docteurs_tree).pack(side="left", padx=5)

        self.tree_docteurs = ttk.Treeview(frame, columns=("ID", "Nom", "Spécialité", "Localisation"), show="headings")
        for col in self.tree_docteurs["columns"]:
            self.tree_docteurs.heading(col, text=col)
            self.tree_docteurs.column(col, width=200)
        self.tree_docteurs.pack(fill="both", expand=True, pady=5)

        action_frame = ttk.Frame(frame)
        action_frame.pack(fill="x", pady=5)
        ttk.Button(action_frame, text="Supprimer", command=self.supprimer_docteur).pack(side="left", padx=5)

        self.refresh_docteurs_tree()

    def refresh_docteurs_tree(self):
        """Met à jour la liste des docteurs."""
        for i in self.tree_docteurs.get_children():
            self.tree_docteurs.delete(i)
        conn = db.connect()
        cur = conn.cursor()
        cur.execute("SELECT * FROM docteurs ORDER BY nom")
        for row in cur.fetchall():
            self.tree_docteurs.insert("", "end", values=row)
        conn.close()

    def get_selected_docteur_id(self):
        """Récupère l'ID du docteur sélectionné."""
        selected = self.tree_docteurs.selection()
        if not selected:
            messagebox.showerror("Erreur", "Veuillez sélectionner un docteur.")
            return None
        return self.tree_docteurs.item(selected[0])['values'][0]

    def ajout_docteur_dialog(self):
        """Ouvre la fenêtre d'ajout de docteur."""
        dialog = tk.Toplevel(self.root)
        dialog.title("Ajouter un Docteur")
        dialog.geometry("400x250")
        dialog.transient(self.root)
        dialog.grab_set()

        fields = {}
        labels = ["Nom", "Spécialité", "Localisation"]
        for i, label in enumerate(labels):
            ttk.Label(dialog, text=label + ":").grid(row=i, column=0, padx=10, pady=10, sticky="w")
            entry = ttk.Entry(dialog, width=30)
            entry.grid(row=i, column=1, padx=10, pady=10)
            fields[label.lower()] = entry

        def save():
            if not fields['nom'].get():
                messagebox.showerror("Erreur", "Le nom du docteur est obligatoire.", parent=dialog)
                return
            conn = db.connect()
            cur = conn.cursor()
            cur.execute("INSERT INTO docteurs(nom, specialite, localisation) VALUES (?, ?, ?)",
                        (fields['nom'].get(), fields['spécialité'].get(), fields['localisation'].get()))
            conn.commit()
            conn.close()
            messagebox.showinfo("Succès", "Docteur ajouté.", parent=dialog)
            self.refresh_docteurs_tree()
            # Mettre à jour la liste dans l'onglet ordonnances
            self.setup_ordonnances_tab()
            dialog.destroy()

        ttk.Button(dialog, text="Enregistrer", command=save).grid(row=len(labels), column=0, columnspan=2, pady=20)

    def supprimer_docteur(self):
        """Supprime le docteur sélectionné."""
        docteur_id = self.get_selected_docteur_id()
        if not docteur_id: return
        
        if messagebox.askyesno("Confirmation", "Êtes-vous sûr de vouloir supprimer ce docteur ?"):
            conn = db.connect()
            cur = conn.cursor()
            cur.execute("DELETE FROM docteurs WHERE id=?", (docteur_id,))
            conn.commit()
            conn.close()
            messagebox.showinfo("Succès", "Docteur supprimé.")
            self.refresh_docteurs_tree()
            self.setup_ordonnances_tab() # Recharger pour mettre à jour la liste des docteurs


if __name__ == "__main__":
    root = tk.Tk()
    app = CabinetApp(root)
    root.mainloop()