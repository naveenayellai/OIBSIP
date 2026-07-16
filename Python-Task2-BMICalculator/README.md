# Premium BMI Calculator (Advanced)

A modern, highly-polished, and fully functional BMI (Body Mass Index) Calculator application developed using Python and Tkinter for the Oasis Infobyte Internship Task.

This application features a rich, responsive dark-slate design, detailed visual feedback using a custom-themed colors framework, a real-time animated Canvas-based BMI indicator gauge, comprehensive validation routines, and a split-screen dashboard integration connecting directly to an SQLite database history log.

---

## 🌟 Key Features

- **Beautiful Dark Slate Interactive Dashboard**: Follows modern UI web design best practices (Curated slate `#0f172a` palette, colored highlights, micro-actions).
- **Custom Visual BMI Segment Gauge**: Automatically highlights classification regions and animates a pointer indicator matching your calculations.
- **Double-Pane Layout Transition**: Seamlessly expand or collapse the window to reveal the embedded Database History registry of previously stored records.
- **Comprehensive Validation Checks**:
  - Validates numeric-only heights and weights.
  - Automatically identifies whether height was inputted in centimeters (`cm`) instead of meters (`m`) and prompts the user with corrective guidelines.
  - Blocks empty submissions, zero values, negative entries, and invalid name patterns with clean inline error-state warnings.
- **SQLite Database Support**:
  - Automatically initializes a database file `bmi_records.db` on first launch.
  - Records the calculations including Name, Weight, Height, BMI, status, and precise timestamp.
  - Allows searching/filtering records in real-time.
  - Includes options to delete selected individual items or wipe the database history entirely.
- **Responsive Animations & Hover States**: Clean button transitions and responsive visual feedback.

---

## 🛠️ Technologies Used

- **Language**: Python 3.8+
- **GUI Toolkit**: Tkinter & TTK
- **Database Engine**: SQLite3
- **Styling**: Standard Tkinter custom canvas objects, ttk styles, and hex-encoded styling cards.

---

## 📂 Project Structure

```text
OIBSIP/Python-Task2-BMICalculator/
│
├── main.py            # Primary GUI application script housing interface, event loops, logic, and animations
├── database.py        # Database management module specifying SQLite connections, schema initialization, and data CRUD routines
├── requirements.txt   # File declaring dependencies (standard library only)
└── README.md          # Comprehensive project documentation
```

---

## 🚀 Installation & Build Steps

Since the application leverages Python's built-in standard libraries (`tkinter`, `sqlite3`), there are **no external dependencies** you need to install via `pip`.

### Prerequisites
Make sure Python 3 is installed on your system. You can verify your version by running:
```bash
python --version
```

*(Note for Linux users: Some Linux distributions do not package Tkinter by default. You can install it using `sudo apt-get install python3-tk` if needed).*

---

## 📖 How to Run the App

1. Clone or download this project's files into the designated internship folder:
   `OIBSIP/Python-Task2-BMICalculator/`
2. Open your terminal/command prompt and navigate to the directory:
   ```bash
   cd path/to/OIBSIP/Python-Task2-BMICalculator
   ```
3. Run the application:
   ```bash
   python main.py
   ```

---

## 🖼️ Application Preview & Guidelines

### ⚡ Using the Calculator
- **Inputs**: Provide a user name, weight in kilograms, and height in meters (e.g., `1.75`).
- **Auto-Correction Alert**: If you accidentally enter height in centimeters (like `175`), the app will display a friendly inline message suggesting `1.75`.
- **Classification Categories**:
  - 🔵 **Blue** – Underweight (BMI < 18.5)
  - 🟢 **Green** – Normal (BMI 18.5 – 24.9)
  - 🟠 **Orange** – Overweight (BMI 25.0 – 29.9)
  - 🔴 **Red** – Obese (BMI ≥ 30.0)

### 📊 Accessing and Filtering Records
- Click the **History ➔** button to expand the app layout and view past records log.
- Use the **Search User** text block to lookup entries matching specific user names instantly.
- Highlight any record row in the table and click **Delete Selected** to discard it.
- Wipe all history safely using **Clear All History**.
- Click **➔ Inputs** to collapse the history page and focus on calculations.
