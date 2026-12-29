import tkinter as tk
from tkinter import messagebox, ttk

# --- 1. EXPANDED DATABASE ---
# Route-specific fares (Solo Price) for multiple cities
FARE_DATA = {
    "Surat": {
        ("Railway Station", "SVNIT Gate"): 60,
        ("Railway Station", "VR Mall"): 80,
        ("Adajan", "VR Mall"): 50,
        ("Udhna Station", "Sachin GIDC"): 70,
        ("Vesu", "Dumas Beach"): 100 
    },                
    "Bardoli & Tarsadi": {
        ("Bardoli Station", "BVM College"): 40,
        ("Bus Stand", "BVM College"): 30,
        ("Bardoli Station", "Uka Tarsadia University"): 50,
        ("Tarsadi", "Bardoli Bus Stand"): 20
    },
    "Ahmedabad": {
        ("Kalupur Station", "IIM Ahmedabad"): 120,
        ("SG Highway", "Bopal"): 80,
        ("Navrangpura", "Kankaria Lake"): 100
    },
    "Vadodara": {
        ("Railway Station", "MS University"): 40,
        ("Alkapuri", "Sayaji Baug"): 50
    },      
    "Navsari": {
        ("Navsari Station", "Lunsikui"): 30,
        ("Grid", "Tigra"): 40
    },
    "Rajasthan": {
        ("jaipur","ajmer"): 80,
        ("jodhupur","udaipur"): 50

    }
}

active_requests = []

class SplitItAppUpdated:
    def __init__(self, root):
        self.root = root
        self.root.title("Split-It: Smart Rickshaw Pooling")
        self.root.geometry("750x450") # Wider to fit the status board
        self.root.configure(bg="#f4f6f9")

        # Custom Styling
        style = ttk.Style() 
        style.configure("TCombobox", padding=5)
        style.configure("TFrame", background="#f4f6f9")

        # --- HEADER ---
        header = tk.Label(root, text="🛺 SPLIT-IT: RICKSHAW POOLING", font=("Segoe UI", 20, "bold"), bg="#f4f6f9", fg="#2c3e50")
        header.pack(pady=15)

        # --- MAIN CONTAINER ---
        main_frame = ttk.Frame(root)
        main_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # --- LEFT PANEL: USER INPUT ---
        input_frame = tk.LabelFrame(main_frame, text=" Book a Ride ", font=("Segoe UI", 12, "bold"), bg="#ffffff", padx=15, pady=15)
        input_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))

        tk.Label(input_frame, text="Your Name:", bg="#ffffff", font=("Segoe UI", 10)).grid(row=0, column=0, sticky="w", pady=10)
        self.name_entry = ttk.Entry(input_frame, width=25, font=("Segoe UI", 10))
        self.name_entry.grid(row=0, column=1, pady=10)

        tk.Label(input_frame, text="City:", bg="#ffffff", font=("Segoe UI", 10)).grid(row=1, column=0, sticky="w", pady=10)
        self.city_var = tk.StringVar()
        self.city_combo = ttk.Combobox(input_frame, textvariable=self.city_var, values=list(FARE_DATA.keys()), state="readonly", width=23)
        self.city_combo.grid(row=1, column=1, pady=10)
        self.city_combo.bind("<<ComboboxSelected>>", self.load_routes)

        tk.Label(input_frame, text="Select Route:", bg="#ffffff", font=("Segoe UI", 10)).grid(row=2, column=0, sticky="w", pady=10)
        self.route_var = tk.StringVar()
        self.route_combo = ttk.Combobox(input_frame, textvariable=self.route_var, state="disabled", width=23)
        self.route_combo.grid(row=2, column=1, pady=10)
        self.route_combo.bind("<<ComboboxSelected>>", self.show_fare)

        # Fare Display
        self.info_label = tk.Label(input_frame, text="Select a route to see fare details", font=("Segoe UI", 10, "italic"), bg="#ffffff", fg="#7f8c8d")
        self.info_label.grid(row=3, column=0, columnspan=2, pady=15)

        # Match Button
        self.match_btn = tk.Button(input_frame, text="FIND PARTNER", command=self.process_request, 
                                   bg="#27ae60", fg="white", font=("Segoe UI", 11, "bold"), relief="flat", cursor="hand2")
        self.match_btn.grid(row=4, column=0, columnspan=2, pady=10, ipadx=20, ipady=5)

        # --- RIGHT PANEL: LIVE STATUS BOARD ---
        status_frame = tk.LabelFrame(main_frame, text=" Live Waiting Pool ", font=("Segoe UI", 12, "bold"), bg="#ffffff", padx=10, pady=10)
        status_frame.pack(side="right", fill="both", expand=True)

        self.status_listbox = tk.Listbox(status_frame, font=("Consolas", 10), bg="#fdfefe", selectbackground="#3498db", relief="flat")
        self.status_listbox.pack(fill="both", expand=True)
        
        # Initial status update
        self.update_status_board()

    # --- LOGIC FUNCTIONS ---
    def load_routes(self, event):
        city = self.city_var.get()
        # Create user-friendly route strings
        routes = [f"{r[0]} ➔ {r[1]}" for r in FARE_DATA[city].keys()]
        self.route_combo.config(state="readonly", values=routes)
        self.route_var.set('') # Clear previous selection
        self.info_label.config(text="Select a route to see fare details", fg="#7f8c8d")
        
    def show_fare(self, event):
        city = self.city_var.get()
        route_text = self.route_var.get()
        if not route_text: return
        
        p, d = route_text.split(" ➔ ")
        fare = FARE_DATA[city][(p, d)]
        self.info_label.config(text=f"Solo Fare: ₹{fare}  |  Shared Fare: ₹{fare/2} per person", fg="#2980b9", font=("Segoe UI", 10, "bold"))

    def process_request(self):
        name = self.name_entry.get().strip()
        city = self.city_var.get()
        route = self.route_var.get()

        if not name or not city or not route:
            messagebox.showwarning("Missing Input", "Please fill in your Name, City, and Route.")
            return

        # Matching Logic
        for req in active_requests:
            if req['city'] == city and req['route'] == route and req['name'] != name:
                p, d = route.split(" ➔ ")
                total_fare = FARE_DATA[city][(p, d)]
                
                # Match found popup
                messagebox.showinfo("🎉 Match Found!", 
                                    f"Partner Matched: {req['name']}\n"
                                    f"Route: {route}\n"
                                    f"Your Share: ₹{total_fare/2}")
                
                # Remove matched user from pool and update UI
                active_requests.remove(req)
                self.name_entry.delete(0, tk.END) # Clear name field
                self.update_status_board()
                return

        # Add to waiting list if no match
        active_requests.append({"name": name, "city": city, "route": route})
        self.name_entry.delete(0, tk.END)
        self.update_status_board()
        messagebox.showinfo("⏳ Searching", "No match yet. You have been added to the waiting pool.")

    def update_status_board(self):
        self.status_listbox.delete(0, tk.END)
        if not active_requests:
            self.status_listbox.insert(tk.END, "No one is currently waiting.")
            self.status_listbox.itemconfig(0, fg="#7f8c8d")
        else:
            for i, req in enumerate(active_requests):
                display_text = f"👤 {req['name']} | {req['city']} | {req['route']}"
                self.status_listbox.insert(tk.END, display_text)

if __name__ == "__main__":
    root = tk.Tk()
    app = SplitItAppUpdated(root)
    root.mainloop()