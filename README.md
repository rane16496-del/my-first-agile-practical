# Hotel Management Dashboard using Flask
how many hotels

A premium, multi-tenant Hotel Management System allowing owners to manage rooms, bookings, customers, and billing with a modern "Dark Glass" UI.

## 🚀 How to Run in VS Code

### 1. Prerequisites
Ensure you have **Python** installed. You can check by running:
```bash
python --version
```

### 2. Open the Project
1.  Open **VS Code**.
2.  Go to **File** > **Open Folder**.
3.  Select the folder where you saved this project (e.g., `hotel_management`).

### 3. Install Dependencies
Open the Terminal in VS Code (**Ctrl + `**) and run the following commands to install the required libraries:

```bash
pip install -r requirements.txt
```
*(Note: Use `pip3` if you are on Mac/Linux)*

### 4. Run the Application
In the same terminal, start the server by running:

```bash
python app.py
```

### 5. Access the Dashboard
Once the server is running, you will see output like `Running on http://127.0.0.1:5000`.
Open your browser and click:
👉 **[http://127.0.0.1:5000](http://127.0.0.1:5000)**

---

## 🔑 Login Credentials
If you are logged out, use the admin account:
- **Email**: `admin@easystay.com`
- **Password**: `password123`

## 🛠 Features
- **Dashboard**: View Occupancy, Total Revenue.
- **Rooms**: Add and Manage Rooms along with images.
- **Bookings**: Create bookings, auto-calculate bills.
- **Checkout**: One-click early checkout to free up rooms.
- **Bills**: View and Print Invoices.
- **Multi-Tenant**: Secure isolation for each Hotel Owner.

## 📂 Project Structure
- `app.py`: Main backend logic (Flask).
- `database.py`: Database management (SQLite).
- `templates/`: HTML files for all pages.
- `static/css/`: Stylesheets for the UI.
- `hotel.db`: SQLite database file (created automatically).

## ❓ Troubleshooting

### Server Won't Stop?
If `Ctrl + C` doesn't stop the server, you can force kill it by running this command in the terminal:

```powershell
taskkill /F /IM python.exe
```
*(This will close all running Python programs)*
