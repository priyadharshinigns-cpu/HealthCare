import tkinter as tk
from tkinter import filedialog, messagebox
import json, os, datetime

# =====================
# FILES
# =====================
DATA_FILE = "pulse_profile.json"
LOG_FILE = "pulse_emergency_log.txt"

# =====================
# SIMULATED HOSPITAL
# =====================
HOSPITAL = {
    "name": "City Emergency Hospital",
    "number": "+91 90000 11111"
}

# =====================
# COLORS (MILD + FUTURISTIC)
# =====================
BG = "#070b1f"
CARD = "#0f1738"
TEXT = "#eef2ff"
SOFT = "#a6aedf"
ACCENT = "#6ef2c2"
GLOW1 = "#3364d7"
GLOW2 = "#361176"
ALERT = "#010145"

root = tk.Tk()
root.title("Pulse")
root.geometry("420x780")
root.configure(bg=BG)

profile = {}

# =====================
# UTILS
# =====================
def clear():
    for w in root.winfo_children():
        w.destroy()

def save_profile():
    with open(DATA_FILE, "w") as f:
        json.dump(profile, f)

def load_profile():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return None

def logout():
    if os.path.exists(DATA_FILE):
        os.remove(DATA_FILE)
    profile_page()

# =====================
# PAGE 1 – PROFILE
# =====================
def profile_page():
    clear()

    tk.Label(root, text="Pulse",
             fg=TEXT, bg=BG,
             font=("Helvetica", 32, "bold")
    ).pack(pady=(30, 4))

    tk.Label(root, text="Profile Login",
             fg=SOFT, bg=BG).pack(pady=(0, 25))

    card = tk.Frame(root, bg=CARD)
    card.pack(padx=24, pady=10, fill="x")

    tk.Label(card, text="Name", fg=SOFT, bg=CARD).pack(anchor="w", padx=16, pady=(14, 2))
    name = tk.Entry(card)
    name.pack(fill="x", padx=16)

    tk.Label(card, text="Age", fg=SOFT, bg=CARD).pack(anchor="w", padx=16, pady=(10, 2))
    age = tk.Entry(card, width=6)
    age.pack(anchor="w", padx=16)

    tk.Label(card, text="Medical History (document)",
             fg=SOFT, bg=CARD).pack(anchor="w", padx=16, pady=(12, 4))

    file_label = tk.Label(card, text="No file attached",
                          fg=SOFT, bg=CARD)
    file_label.pack(anchor="w", padx=16)

    def attach_file():
        path = filedialog.askopenfilename()
        if path:
            profile["medical_file"] = path
            file_label.config(text=os.path.basename(path))

    tk.Button(card, text="Attach File",
              command=attach_file,
              bg=ACCENT, fg="#041414",
              relief="flat").pack(anchor="w", padx=16, pady=(6, 14))

    tk.Label(card, text="Emergency Contacts (max 5)",
             fg=SOFT, bg=CARD).pack(anchor="w", padx=16)

    contacts = []
    entry = tk.Entry(card)
    entry.pack(fill="x", padx=16, pady=4)

    contact_label = tk.Label(card, text="",
                             fg=SOFT, bg=CARD, wraplength=260)
    contact_label.pack(anchor="w", padx=16)

    def add_contact():
        if entry.get() and len(contacts) < 5:
            contacts.append(entry.get())
            contact_label.config(text=" • ".join(contacts))
            entry.delete(0, tk.END)

    tk.Button(card, text="+ Add Contact",
              command=add_contact,
              bg=GLOW1, fg="black",
              relief="flat").pack(anchor="w", padx=16, pady=(6, 14))

    def save():
        if not name.get() or not age.get():
            messagebox.showerror("Error", "Name and age required")
            return

        profile.update({
            "name": name.get(),
            "age": age.get(),
            "contacts": contacts
        })

        save_profile()
        emergency_page()

    tk.Button(root, text="Save & Continue",
              command=save,
              bg=ACCENT, fg="#041414",
              relief="flat",
              padx=36, pady=12).pack(pady=30)

# =====================
# PAGE 2 – EMERGENCY
# =====================
def emergency_page():
    clear()
    data = load_profile()

    tk.Label(root, text="Pulse",
             fg=TEXT, bg=BG,
             font=("Helvetica", 32, "bold")
    ).pack(pady=(26, 4))

    tk.Label(root,
             text=f"{data['name']} • {data['age']} yrs",
             fg=SOFT, bg=BG).pack()

    tk.Label(root,
             text="Emergency Contacts",
             fg=SOFT, bg=BG).pack(pady=(10, 2))

    tk.Label(root,
             text=" • ".join(data["contacts"]),
             fg=TEXT, bg=BG,
             wraplength=300).pack(pady=(0, 16))

    canvas = tk.Canvas(root, width=300, height=300,
                       bg=BG, highlightthickness=0)
    canvas.pack(pady=10)

    circle = canvas.create_oval(80, 80, 220, 220,
                               fill=GLOW1, outline="")

    status = tk.Label(root,
                      text="Double-tap for emergency",
                      fg=SOFT, bg=BG)
    status.pack(pady=10)

    glow = True
    def animate():
        nonlocal glow
        canvas.itemconfig(circle, fill=GLOW1 if glow else GLOW2)
        glow = not glow
        root.after(900, animate)

    animate()

    def send_emergency(event):
        canvas.itemconfig(circle, fill=ALERT)
        status.config(text="Emergency alert sent")

        with open(LOG_FILE, "a") as f:
            f.write(
                f"EMERGENCY ALERT\n"
                f"Name: {data['name']}\n"
                f"Age: {data['age']}\n"
                f"Hospital: {HOSPITAL['name']} ({HOSPITAL['number']})\n"
                f"Contacts: {', '.join(data['contacts'])}\n"
                f"Time: {datetime.datetime.now()}\n\n"
            )

        messagebox.showwarning(
            "Emergency Sent",
            f"Hospital notified:\n{HOSPITAL['name']}"
        )

    canvas.bind("<Double-Button-1>", send_emergency)

    tk.Button(root, text="Log out / Switch Profile",
              command=logout,
              bg="#2b335f", fg=TEXT,
              relief="flat",
              padx=20, pady=8).pack(pady=24)

# =====================
# START
# =====================
if load_profile():
    emergency_page()
else:
    profile_page()

root.mainloop()
