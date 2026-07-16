import tkinter as tk
from tkinter import ttk, messagebox
import database
import re
import math
import os

class BMICalculatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced BMI Calculator")
        
        # Modern flat UI colors (Slate and vibrant accents)
        self.colors = {
            "bg_dark": "#0f172a",          # slate-900
            "bg_card": "#1e293b",          # slate-800
            "bg_input": "#334155",         # slate-700
            "border": "#475569",           # slate-600
            "text_primary": "#f8fafc",     # slate-50
            "text_secondary": "#94a3b8",   # slate-400
            "accent": "#6366f1",            # indigo-500
            "accent_hover": "#4f46e5",      # indigo-600
            "accent_secondary": "#475569",  # slate-600
            "accent_sec_hover": "#334155",  # slate-700
            "danger": "#ef4444",            # red-500
            "danger_hover": "#dc2626",      # red-600
            
            # Health categories colors
            "underweight": "#60a5fa",       # blue-400
            "normal": "#34d399",            # green-400
            "overweight": "#fb923c",        # orange-400
            "obese": "#f87171"              # red-400
        }
        
        # Load custom fonts
        self.font_title = ("Segoe UI", 18, "bold")
        self.font_subtitle = ("Segoe UI", 11, "bold")
        self.font_body = ("Segoe UI", 10)
        self.font_button = ("Segoe UI", 10, "bold")
        self.font_result_num = ("Segoe UI", 36, "bold")
        self.font_result_cat = ("Segoe UI", 14, "bold")

        # Window state
        self.history_visible = False
        
        # Set window icon (if exists, else skip)
        # Configure overall window geometry and background
        self.root.configure(bg=self.colors["bg_dark"])
        self.root.resizable(False, False)
        
        # Initialize database
        try:
            database.init_db()
        except Exception as e:
            messagebox.showerror("Database Error", f"Could not initialize SQLite database:\n{e}")

        # Set default window size (collapsed history)
        self.collapsed_width = 460
        self.expanded_width = 1080
        self.app_height = 680
        
        # Center window on screen initially
        self.center_window(self.collapsed_width, self.app_height)
        
        # Main layout frame container
        self.main_container = tk.Frame(self.root, bg=self.colors["bg_dark"])
        self.main_container.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Create UI components
        self.create_left_pane()
        self.create_right_pane()
        
        # Animate initial gauge state
        self.current_needle_pos = 10.0  # Min BMI
        self.update_gauge(10.0, "normal")

    def center_window(self, width, height):
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def create_left_pane(self):
        """Creates the calculator inputs and BMI results configuration."""
        self.left_pane = tk.Frame(self.main_container, bg=self.colors["bg_dark"], width=430)
        self.left_pane.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
        self.left_pane.grid_rowconfigure(2, weight=1) # Allow result card to scale nicely
        
        # --- Header ---
        header_frame = tk.Frame(self.left_pane, bg=self.colors["bg_dark"])
        header_frame.pack(fill="x", pady=(0, 15))
        
        title_label = tk.Label(
            header_frame, 
            text="BMI CALCULATOR", 
            font=self.font_title, 
            bg=self.colors["bg_dark"], 
            fg=self.colors["accent"]
        )
        title_label.pack(side="left")
        
        # --- Input Section Card ---
        input_card = tk.Frame(
            self.left_pane, 
            bg=self.colors["bg_card"], 
            highlightbackground=self.colors["border"], 
            highlightthickness=1
        )
        input_card.pack(fill="x", pady=(0, 15))
        
        # Inner padding frame
        inner_input = tk.Frame(input_card, bg=self.colors["bg_card"])
        inner_input.pack(fill="x", padx=15, pady=15)
        
        # 1. User Name Input
        tk.Label(
            inner_input, 
            text="NAME", 
            font=self.font_subtitle, 
            bg=self.colors["bg_card"], 
            fg=self.colors["text_secondary"]
        ).grid(row=0, column=0, sticky="w", pady=(0, 5))
        
        self.entry_name = tk.Entry(
            inner_input, 
            bg=self.colors["bg_input"], 
            fg=self.colors["text_primary"],
            insertbackground=self.colors["text_primary"],
            font=self.font_body, 
            relief="flat", 
            bd=0,
            highlightthickness=1,
            highlightbackground=self.colors["border"],
            highlightcolor=self.colors["accent"]
        )
        self.entry_name.grid(row=1, column=0, columnspan=2, sticky="ew", ipady=8, pady=(0, 15))
        
        # 2. Weight input
        tk.Label(
            inner_input, 
            text="WEIGHT (kg)", 
            font=self.font_subtitle, 
            bg=self.colors["bg_card"], 
            fg=self.colors["text_secondary"]
        ).grid(row=2, column=0, sticky="w", pady=(0, 5))
        
        self.entry_weight = tk.Entry(
            inner_input, 
            bg=self.colors["bg_input"], 
            fg=self.colors["text_primary"],
            insertbackground=self.colors["text_primary"],
            font=self.font_body, 
            relief="flat", 
            bd=0,
            highlightthickness=1,
            highlightbackground=self.colors["border"],
            highlightcolor=self.colors["accent"]
        )
        self.entry_weight.grid(row=3, column=0, sticky="ew", ipady=8, padx=(0, 10), pady=(0, 15))
        
        # 3. Height input
        tk.Label(
            inner_input, 
            text="HEIGHT (m)", 
            font=self.font_subtitle, 
            bg=self.colors["bg_card"], 
            fg=self.colors["text_secondary"]
        ).grid(row=2, column=1, sticky="w", pady=(0, 5))
        
        self.entry_height = tk.Entry(
            inner_input, 
            bg=self.colors["bg_input"], 
            fg=self.colors["text_primary"],
            insertbackground=self.colors["text_primary"],
            font=self.font_body, 
            relief="flat", 
            bd=0,
            highlightthickness=1,
            highlightbackground=self.colors["border"],
            highlightcolor=self.colors["accent"]
        )
        self.entry_height.grid(row=3, column=1, sticky="ew", ipady=8, pady=(0, 15))
        
        # Configure columns equal width
        inner_input.columnconfigure(0, weight=1)
        inner_input.columnconfigure(1, weight=1)
        
        # 4. Input Fields Info labels for invalidation messaging
        self.error_label = tk.Label(
            inner_input,
            text="",
            font=self.font_body,
            bg=self.colors["bg_card"],
            fg=self.colors["danger"]
        )
        self.error_label.grid(row=4, column=0, columnspan=2, sticky="w", pady=(0, 10))
        self.error_label.grid_remove() # Hidden by default
        
        # 5. Buttons Section
        btn_frame = tk.Frame(inner_input, bg=self.colors["bg_card"])
        btn_frame.grid(row=5, column=0, columnspan=2, sticky="ew")
        btn_frame.columnconfigure(0, weight=2)
        btn_frame.columnconfigure(1, weight=1)
        btn_frame.columnconfigure(2, weight=1)
        
        # Create buttons
        self.btn_calculate = tk.Button(
            btn_frame,
            text="Calculate BMI",
            font=self.font_button,
            bg=self.colors["accent"],
            fg=self.colors["text_primary"],
            activebackground=self.colors["accent_hover"],
            activeforeground=self.colors["text_primary"],
            bd=0,
            relief="flat",
            command=self.calculate_bmi,
            cursor="hand2"
        )
        self.btn_calculate.grid(row=0, column=0, sticky="ew", ipady=8, padx=(0, 5))
        
        self.btn_clear = tk.Button(
            btn_frame,
            text="Clear",
            font=self.font_button,
            bg=self.colors["accent_secondary"],
            fg=self.colors["text_primary"],
            activebackground=self.colors["accent_sec_hover"],
            activeforeground=self.colors["text_primary"],
            bd=0,
            relief="flat",
            command=self.clear_fields,
            cursor="hand2"
        )
        self.btn_clear.grid(row=0, column=1, sticky="ew", ipady=8, padx=5)

        self.btn_history = tk.Button(
            btn_frame,
            text="History ➔",
            font=self.font_button,
            bg=self.colors["accent_secondary"],
            fg=self.colors["text_primary"],
            activebackground=self.colors["accent_sec_hover"],
            activeforeground=self.colors["text_primary"],
            bd=0,
            relief="flat",
            command=self.toggle_history,
            cursor="hand2"
        )
        self.btn_history.grid(row=0, column=2, sticky="ew", ipady=8, padx=(5, 0))

        # Setup hover transitions
        self.bind_button_hover(self.btn_calculate, self.colors["accent"], self.colors["accent_hover"])
        self.bind_button_hover(self.btn_clear, self.colors["accent_secondary"], self.colors["accent_sec_hover"])
        self.bind_button_hover(self.btn_history, self.colors["accent_secondary"], self.colors["accent_sec_hover"])

        # --- Result Display Card ---
        self.result_card = tk.Frame(
            self.left_pane, 
            bg=self.colors["bg_card"], 
            highlightbackground=self.colors["border"], 
            highlightthickness=1
        )
        self.result_card.pack(fill="both", expand=True)
        
        self.inner_result = tk.Frame(self.result_card, bg=self.colors["bg_card"])
        self.inner_result.pack(fill="both", expand=True, padx=15, pady=15)
        self.inner_result.grid_columnconfigure(0, weight=1)
        
        # Result Header Text
        tk.Label(
            self.inner_result,
            text="YOUR BMI RESULT",
            font=self.font_subtitle,
            bg=self.colors["bg_card"],
            fg=self.colors["text_secondary"]
        ).pack(anchor="n", pady=(0, 10))

        # BMI Value label
        self.lbl_bmi_value = tk.Label(
            self.inner_result,
            text="--.-",
            font=self.font_result_num,
            bg=self.colors["bg_card"],
            fg=self.colors["text_secondary"]
        )
        self.lbl_bmi_value.pack(anchor="center")
        
        # Classification Label
        self.lbl_bmi_cat = tk.Label(
            self.inner_result,
            text="Calculate to view category",
            font=self.font_result_cat,
            bg=self.colors["bg_card"],
            fg=self.colors["text_secondary"]
        )
        self.lbl_bmi_cat.pack(anchor="center", pady=(5, 10))

        # BMI gauge canvas
        self.gauge_canvas = tk.Canvas(
            self.inner_result,
            width=380,
            height=60,
            bg=self.colors["bg_card"],
            highlightthickness=0
        )
        self.gauge_canvas.pack(fill="x", pady=10)
        self.draw_gauge_base()

        # Recommendation Frame
        self.lbl_recommendation = tk.Label(
            self.inner_result,
            text="Fill in your name, weight, and height to get a detailed weight classification and healthy range guidelines.",
            font=self.font_body,
            bg=self.colors["bg_card"],
            fg=self.colors["text_secondary"],
            wraplength=370,
            justify="center"
        )
        self.lbl_recommendation.pack(anchor="center", fill="x", pady=(10, 0))

    def create_right_pane(self):
        """Creates the History List panel layout (hidden on startup)."""
        self.right_pane = tk.Frame(self.main_container, bg=self.colors["bg_dark"])
        # Grid packing is managed dynamically in toggle_history

        # --- History Header & Control ---
        hist_header = tk.Frame(self.right_pane, bg=self.colors["bg_dark"])
        hist_header.pack(fill="x", pady=(0, 15))
        
        tk.Label(
            hist_header,
            text="BMI RECORDS HISTORY",
            font=self.font_title,
            bg=self.colors["bg_dark"],
            fg=self.colors["text_primary"]
        ).pack(side="left")
        
        # Search Box
        search_frame = tk.Frame(self.right_pane, bg=self.colors["bg_dark"])
        search_frame.pack(fill="x", pady=(0, 10))
        
        tk.Label(
            search_frame,
            text="Search User:",
            font=self.font_body,
            bg=self.colors["bg_dark"],
            fg=self.colors["text_secondary"]
        ).pack(side="left", padx=(0, 5))
        
        self.entry_search = tk.Entry(
            search_frame,
            bg=self.colors["bg_input"],
            fg=self.colors["text_primary"],
            insertbackground=self.colors["text_primary"],
            font=self.font_body,
            relief="flat",
            bd=0,
            highlightthickness=1,
            highlightbackground=self.colors["border"],
            highlightcolor=self.colors["accent"]
        )
        self.entry_search.pack(side="left", fill="x", expand=True, ipady=4, padx=5)
        self.entry_search.bind("<KeyRelease>", self.search_history)
        
        self.btn_clear_search = tk.Button(
            search_frame,
            text="✕",
            font=self.font_button,
            bg=self.colors["accent_secondary"],
            fg=self.colors["text_primary"],
            activebackground=self.colors["accent_sec_hover"],
            bd=0,
            relief="flat",
            command=self.clear_search,
            cursor="hand2"
        )
        self.btn_clear_search.pack(side="left", ipadx=6, ipady=2)
        self.bind_button_hover(self.btn_clear_search, self.colors["accent_secondary"], self.colors["accent_sec_hover"])

        # --- History Table (Treeview) ---
        table_container = tk.Frame(
            self.right_pane,
            bg=self.colors["bg_card"],
            highlightbackground=self.colors["border"],
            highlightthickness=1
        )
        table_container.pack(fill="both", expand=True, pady=(0, 15))

        # Stylize the Treeview
        style = ttk.Style()
        style.theme_use("clam")
        
        # Treeview styling configurations
        style.configure("Treeview", 
            background=self.colors["bg_card"],
            foreground=self.colors["text_primary"],
            fieldbackground=self.colors["bg_card"],
            rowheight=30,
            font=self.font_body,
            bd=0
        )
        style.configure("Treeview.Heading", 
            background=self.colors["bg_input"],
            foreground=self.colors["text_primary"],
            font=self.font_subtitle,
            relief="flat"
        )
        style.map("Treeview", 
            background=[("selected", self.colors["accent"])],
            foreground=[("selected", "white")]
        )
        
        # Construct table
        columns = ("id", "name", "weight", "height", "bmi", "category", "datetime")
        self.tree = ttk.Treeview(table_container, columns=columns, show="headings", selectmode="browse")
        
        # Define Headings
        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="Name")
        self.tree.heading("weight", text="Weight (kg)")
        self.tree.heading("height", text="Height (m)")
        self.tree.heading("bmi", text="BMI")
        self.tree.heading("category", text="Category")
        self.tree.heading("datetime", text="Date & Time")
        
        # Configure Columns sizes
        self.tree.column("id", width=40, anchor="center")
        self.tree.column("name", width=120, anchor="w")
        self.tree.column("weight", width=80, anchor="center")
        self.tree.column("height", width=80, anchor="center")
        self.tree.column("bmi", width=60, anchor="center")
        self.tree.column("category", width=100, anchor="center")
        self.tree.column("datetime", width=140, anchor="center")
        
        # Scrollbars
        scrollbar_y = ttk.Scrollbar(table_container, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar_y.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar_y.pack(side="right", fill="y")
        
        # Colors markers for classifications in table rows
        self.tree.tag_configure("Underweight", foreground=self.colors["underweight"])
        self.tree.tag_configure("Normal", foreground=self.colors["normal"])
        self.tree.tag_configure("Overweight", foreground=self.colors["overweight"])
        self.tree.tag_configure("Obese", foreground=self.colors["obese"])

        # --- History footer options ---
        hist_footer = tk.Frame(self.right_pane, bg=self.colors["bg_dark"])
        hist_footer.pack(fill="x")
        
        # Delete Selected Button
        self.btn_delete = tk.Button(
            hist_footer,
            text="Delete Selected",
            font=self.font_button,
            bg=self.colors["danger"],
            fg=self.colors["text_primary"],
            activebackground=self.colors["danger_hover"],
            activeforeground=self.colors["text_primary"],
            bd=0,
            relief="flat",
            command=self.delete_selected,
            cursor="hand2"
        )
        self.btn_delete.pack(side="left", ipady=8, ipadx=10)
        self.bind_button_hover(self.btn_delete, self.colors["danger"], self.colors["danger_hover"])

        # Clear All Button
        self.btn_clear_history = tk.Button(
            hist_footer,
            text="Clear All History",
            font=self.font_button,
            bg=self.colors["accent_secondary"],
            fg=self.colors["text_primary"],
            activebackground=self.colors["accent_sec_hover"],
            activeforeground=self.colors["text_primary"],
            bd=0,
            relief="flat",
            command=self.clear_all_history,
            cursor="hand2"
        )
        self.btn_clear_history.pack(side="right", ipady=8, ipadx=10)
        self.bind_button_hover(self.btn_clear_history, self.colors["accent_secondary"], self.colors["accent_sec_hover"])

    # --- Canvas Gauge Drawing Methods ---
    def draw_gauge_base(self):
        """Draws the static health range color blocks bar."""
        # Canvas properties: 380w, 60h
        # Draw horizontal colorful strip (20px to 360px)
        w = 340
        x_start = 20
        y_start = 20
        y_end = 32
        
        # Colors sections boundaries
        # Underweight (< 18.5) -> Normal (18.5 - 25.0) -> Overweight (25.0 - 30.0) -> Obese (>= 30.0)
        # Using scale [10, 40]
        # x_coords: Underweight (20 to 116), Normal (116 to 190), Overweight (190 to 246), Obese (246 to 360)
        self.gauge_canvas.create_rectangle(20, y_start, 116, y_end, fill=self.colors["underweight"], outline="", tags="base")
        self.gauge_canvas.create_rectangle(116, y_start, 190, y_end, fill=self.colors["normal"], outline="", tags="base")
        self.gauge_canvas.create_rectangle(190, y_start, 246, y_end, fill=self.colors["overweight"], outline="", tags="base")
        self.gauge_canvas.create_rectangle(246, y_start, 360, y_end, fill=self.colors["obese"], outline="", tags="base")
        
        # Draw category threshold ticks (representing 18.5, 25, 30 BMIs)
        self.gauge_canvas.create_line(116, y_start, 116, y_end + 3, fill=self.colors["bg_card"], width=2, tags="base")
        self.gauge_canvas.create_line(190, y_start, 190, y_end + 3, fill=self.colors["bg_card"], width=2, tags="base")
        self.gauge_canvas.create_line(246, y_start, 246, y_end + 3, fill=self.colors["bg_card"], width=2, tags="base")

        # Labels under segments
        self.gauge_canvas.create_text(68, y_end + 12, text="<18.5", fill=self.colors["text_secondary"], font=("Segoe UI", 8), tags="base")
        self.gauge_canvas.create_text(153, y_end + 12, text="18.5-25", fill=self.colors["text_secondary"], font=("Segoe UI", 8), tags="base")
        self.gauge_canvas.create_text(218, y_end + 12, text="25-30", fill=self.colors["text_secondary"], font=("Segoe UI", 8), tags="base")
        self.gauge_canvas.create_text(303, y_end + 12, text="≥30", fill=self.colors["text_secondary"], font=("Segoe UI", 8), tags="base")

    def update_gauge(self, target_bmi, category):
        """Animates/moves the needle indicator on the canvas gauge to point to target_bmi."""
        # Convert BMI [10 to 40] to X coord [20 to 360]
        # x = 20 + ((bmi - 10) / 30) * 340
        
        clamped_bmi = max(10.0, min(40.0, target_bmi))
        target_x = 20 + ((clamped_bmi - 10.0) / 30.0) * 340
        
        # Clear existing needle / indicator elements
        self.gauge_canvas.delete("indicator")
        
        # Draw needle triangle pointing down to bar
        color = self.colors.get(category.lower(), self.colors["text_secondary"])
        needle_y = 17
        
        self.gauge_canvas.create_polygon(
            target_x, needle_y,
            target_x - 7, needle_y - 10,
            target_x + 7, needle_y - 10,
            fill=color,
            outline=self.colors["bg_card"],
            width=1,
            tags="indicator"
        )
        # Small circle indicator inside the needle base
        self.gauge_canvas.create_oval(
            target_x - 3, needle_y - 8,
            target_x + 3, needle_y - 2,
            fill=self.colors["text_primary"],
            outline="",
            tags="indicator"
        )
        
        # If active, write indicator value above needle
        if target_bmi > 10.0:
            formatted_bmi = f"{target_bmi:.1f}"
            self.gauge_canvas.create_text(
                target_x, 3,
                text=formatted_bmi,
                fill=self.colors["text_primary"],
                font=("Segoe UI", 8, "bold"),
                tags="indicator"
            )

    def animate_gauge(self, start_bmi, end_bmi, category, step=0, max_steps=20):
        """Linearly interpolates indicator placement for interactive feeling."""
        if step <= max_steps:
            current_bmi = start_bmi + (end_bmi - start_bmi) * (step / max_steps)
            self.update_gauge(current_bmi, category)
            self.root.after(15, lambda: self.animate_gauge(start_bmi, end_bmi, category, step + 1, max_steps))
            self.current_needle_pos = current_bmi

    # --- Button Hover Bindings ---
    def bind_button_hover(self, btn, base_color, hover_color):
        btn.bind("<Enter>", lambda e: btn.config(bg=hover_color))
        btn.bind("<Leave>", lambda e: btn.config(bg=base_color))

    # --- Controller Actions ---
    def display_error(self, message):
        """Displays inline message and unhides error label, resetting styling."""
        self.error_label.config(text=message, fg=self.colors["danger"])
        self.error_label.grid()
        
    def display_info(self, message):
        """Displays inline informational message in success color."""
        self.error_label.config(text=message, fg=self.colors["normal"])
        self.error_label.grid()
        
    def hide_error(self):
        """Hides validation error messages label."""
        self.error_label.config(text="")
        self.error_label.grid_remove()

    def calculate_bmi(self):
        self.hide_error()
        
        # Get Inputs
        name = self.entry_name.get().strip()
        weight_raw = self.entry_weight.get().replace(",", ".").strip()
        height_raw = self.entry_height.get().replace(",", ".").strip()
        
        # Validation checks
        if not name:
            self.display_error("Error: Please enter a user name.")
            return
            
        # Alphanumeric check is user-friendly but let's make sure it contains readable characters
        if not re.search(r'[a-zA-Z0-9]', name):
            self.display_error("Error: Name must contain alphanumeric characters.")
            return

        # Weight validation
        if not weight_raw:
            self.display_error("Error: Weight field cannot be empty.")
            return
        
        try:
            weight = float(weight_raw)
        except ValueError:
            self.display_error("Error: Weight must be a numeric value.")
            return
            
        if weight <= 0:
            self.display_error("Error: Weight must be positive and greater than zero.")
            return
            
        if weight > 600:
            self.display_error("Error: Weight exceeds practical limits (max 600kg).")
            return

        # Height validation
        if not height_raw:
            self.display_error("Error: Height field cannot be empty.")
            return
            
        try:
            height = float(height_raw)
        except ValueError:
            self.display_error("Error: Height must be a numeric value.")
            return
            
        if height <= 0:
            self.display_error("Error: Height must be positive and greater than zero.")
            return
            
        # Support user-friendly centimeter inputs: if height is between 30 and 300, auto-convert to meters
        auto_converted = False
        if 30.0 <= height <= 300.0:
            height = height / 100.0
            auto_converted = True
        elif height > 3.0:
            self.display_error("Error: Height exceeds human limits (max 3.0m).")
            return
            
        if height < 0.3:
            self.display_error("Error: Height must be realistic (min 0.3m).")
            return

        # Calculation
        bmi = weight / (height * height)
        bmi_rounded = round(bmi, 2)
        
        # Classifications & Colors mapping
        if bmi < 18.5:
            category = "Underweight"
            color_theme = self.colors["underweight"]
            recommendation = "You have an Underweight BMI. Consuming nutrient-rich meals, eating more frequently, and engaging in strength training can help build healthy weight."
        elif 18.5 <= bmi < 25.0:
            category = "Normal"
            color_theme = self.colors["normal"]
            recommendation = "Congratulations! You have a Normal/Healthy BMI. Maintain this with a balanced diet, regular physical exercise (150 minutes/week), and good sleep."
        elif 25.0 <= bmi < 30.0:
            category = "Overweight"
            color_theme = self.colors["overweight"]
            recommendation = "You are classified as Overweight. Portion management, reducing calorie-dense processed snacks, and routine cardiovascular workouts may assist in achieving a normal range."
        else:
            category = "Obese"
            color_theme = self.colors["obese"]
            recommendation = "You are in the Obese weight classification. It is recommended to consult a nutritionist or doctor, focus on healthy eating routines, and perform physical activity to lower health risks."

        # Save to database
        try:
            database.save_record(name, weight, height, bmi_rounded, category)
        except Exception as e:
            messagebox.showerror("Database error", f"Record was calculated, but saving to database failed:\n{e}")

        # Update Result View
        self.lbl_bmi_value.config(text=f"{bmi_rounded:.2f}", fg=color_theme)
        self.lbl_bmi_cat.config(text=category.upper(), fg=color_theme)
        
        final_recommendation = recommendation
        if auto_converted:
            final_recommendation = f"Note: Height was auto-converted from cm to meters ({height:.2f}m).\n\n" + recommendation
            self.display_info(f"Height auto-converted from {height*100:.0f}cm to {height:.2f}m.")
            
        self.lbl_recommendation.config(
            text=final_recommendation, 
            fg=self.colors["text_primary"],
            wraplength=370
        )
        
        # Animate progress gauge
        self.animate_gauge(self.current_needle_pos, bmi_rounded, category)
        
        # Reload history data if open
        if self.history_visible:
            self.load_history_data()

    def clear_fields(self):
        """Resets all configuration, results, error panels, and entry forms."""
        self.entry_name.delete(0, tk.END)
        self.entry_weight.delete(0, tk.END)
        self.entry_height.delete(0, tk.END)
        
        self.hide_error()
        
        # Reset result view card to defaults
        self.lbl_bmi_value.config(text="--.-", fg=self.colors["text_secondary"])
        self.lbl_bmi_cat.config(text="Calculate to view category", fg=self.colors["text_secondary"])
        self.lbl_recommendation.config(
            text="Fill in your name, weight, and height to get a detailed weight classification and healthy range guidelines.",
            fg=self.colors["text_secondary"],
            wraplength=370
        )
        
        # Reset needle to default 
        self.animate_gauge(self.current_needle_pos, 10.0, "normal")
        self.current_needle_pos = 10.0

    def toggle_history(self):
        """Expands the layout dynamically to showcase history database logs."""
        if not self.history_visible:
            # Show History panel on the right side
            self.right_pane.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
            self.main_container.columnconfigure(1, weight=3) # Allow history table relative resizing
            self.main_container.columnconfigure(0, weight=2)
            
            # Expand Window Size
            self.center_window(self.expanded_width, self.app_height)
            self.btn_history.config(text="➔ Inputs")
            
            self.history_visible = True
            
            # Load DB entries
            self.load_history_data()
        else:
            # Hide history panel
            self.right_pane.grid_forget()
            self.main_container.columnconfigure(1, minsize=0, weight=0)
            self.main_container.columnconfigure(0, weight=1)
            
            # Collapse Window Size
            self.center_window(self.collapsed_width, self.app_height)
            self.btn_history.config(text="History ➔")
            
            self.history_visible = False

    def load_history_data(self, search_query=None):
        """Retrieves files list from SQLite and populates tree item list."""
        # Clear current rows
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        try:
            records = database.fetch_records(search_query)
            for row in records:
                # Format weight/height tags for visual highlights
                rec_id, name, weight, height, bmi, category, timestamp = row
                
                # Format floats cleanly
                weight_str = f"{weight:.1f}"
                height_str = f"{height:.2f}"
                bmi_str = f"{bmi:.2f}"
                
                self.tree.insert(
                    "",
                    "end",
                    values=(rec_id, name, weight_str, height_str, bmi_str, category, timestamp),
                    tags=(category,)
                )
        except Exception as e:
            messagebox.showerror("Query Failure", f"Failed to retrieve history logs:\n{e}")

    def search_history(self, event=None):
        """Captures input keystrokes to run search."""
        query = self.entry_search.get()
        self.load_history_data(query)

    def clear_search(self):
        """Clears search filter, reloading all history records."""
        self.entry_search.delete(0, tk.END)
        self.load_history_data()

    def delete_selected(self):
        """Removes user selected record from SQLite."""
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Select Record", "Please highlight a record from the table to delete.")
            return
            
        record_values = self.tree.item(selected_item, "values")
        record_id = record_values[0]
        user_name = record_values[1]
        
        reply = messagebox.askyesno(
            "Confirm Delete", 
            f"Are you sure you want to delete the record for '{user_name}'?"
        )
        if reply:
            try:
                database.delete_record(record_id)
                self.load_history_data()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete record:\n{e}")

    def clear_all_history(self):
        """Wipes database clean with verification popup prompt."""
        # Make sure database is not already empty
        if not self.tree.get_children():
            messagebox.showinfo("History Empty", "There are no history records to clear.")
            return

        reply = messagebox.askyesno(
            "Confirm Clear All", 
            "WARNING: This will permanently erase ALL stored BMI records in database history.\n\nProceed?"
        )
        if reply:
            try:
                database.clear_all_records()
                self.load_history_data()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to clean up records history:\n{e}")

# Entry Point Execution
if __name__ == "__main__":
    root = tk.Tk()
    app = BMICalculatorApp(root)
    root.mainloop()
