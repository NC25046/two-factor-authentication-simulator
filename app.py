"""Run with: python app.py. Tkinter is included with standard Windows Python."""

import csv
from dataclasses import asdict
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from auth import AuthService


class SimulatorApp:
    def __init__(self, root):
        self.root = root
        self.service = AuthService()
        root.title("Two-Factor Authentication Simulator")
        root.geometry("1120x800")
        root.minsize(920, 720)
        root.configure(bg="#edf2f7")
        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure("TFrame", background="#edf2f7")
        style.configure("TLabel", background="#edf2f7", foreground="#172b4d", font=("Segoe UI", 10))
        style.configure("Title.TLabel", font=("Segoe UI", 23, "bold"))
        style.configure("Heading.TLabel", font=("Segoe UI", 12, "bold"))
        style.configure("TButton", padding=(12, 7), font=("Segoe UI", 10))
        style.configure("TLabelframe", background="#edf2f7")
        style.configure("TLabelframe.Label", font=("Segoe UI", 11, "bold"), foreground="#172b4d")
        style.configure("Treeview", rowheight=25, font=("Segoe UI", 9))

        page = ttk.Frame(root, padding=22)
        page.pack(fill="both", expand=True)
        ttk.Label(page, text="Two-Factor Authentication", style="Title.TLabel").pack(anchor="w")
        ttk.Label(page, text="A classroom simulator • Password + time-based one-time code").pack(anchor="w", pady=(2, 8))
        ttk.Label(page, text="Use practice credentials only. Accounts and logs reset when you close the app.").pack(anchor="w")
        self.state_text = tk.StringVar(value="STEP 1  •  Create a practice account")
        ttk.Label(page, textvariable=self.state_text, style="Heading.TLabel").pack(anchor="w", pady=(14, 10))

        columns = ttk.Frame(page)
        columns.pack(fill="x")
        columns.columnconfigure((0, 1), weight=1, uniform="panels")
        login = ttk.LabelFrame(columns, text="Login & enrollment", padding=14)
        login.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self.username = tk.StringVar(value="student")
        self.password = tk.StringVar()
        self.otp = tk.StringVar()
        self._field(login, "Username", self.username, 0)
        self.password_entry = self._field(login, "Practice password (8–128 characters)", self.password, 2, show="•")
        buttons = ttk.Frame(login)
        buttons.grid(row=4, column=0, sticky="ew", pady=8)
        ttk.Button(buttons, text="Create account", command=self.register).pack(side="left", padx=(0, 8))
        ttk.Button(buttons, text="1. Check password", command=self.check_password).pack(side="left")
        self.otp_entry = self._field(login, "Six-digit authenticator code", self.otp, 5)
        self.otp_entry.configure(state="disabled")
        self.verify_button = ttk.Button(login, text="2. Verify code", command=self.verify)
        self.verify_button.grid(row=7, column=0, sticky="ew", pady=(8, 0))
        self.verify_button.configure(state="disabled")
        ttk.Button(login, text="Log out / cancel challenge", command=self.logout).grid(row=8, column=0, sticky="ew", pady=(6, 0))
        login.columnconfigure(0, weight=1)

        phone = ttk.LabelFrame(columns, text="Simulated authenticator device", padding=14)
        phone.grid(row=0, column=1, sticky="nsew")
        ttk.Label(phone, text="Select a practice account:").pack(anchor="w")
        self.device_user = tk.StringVar()
        self.selector = ttk.Combobox(phone, textvariable=self.device_user, state="readonly")
        self.selector.pack(fill="x", pady=(4, 12))
        self.code_text = tk.StringVar(value="— — — — — —")
        ttk.Label(phone, textvariable=self.code_text, font=("Consolas", 34, "bold")).pack(pady=8)
        self.countdown = tk.StringVar(value="Create an account to generate codes")
        ttk.Label(phone, textvariable=self.countdown).pack()
        self.progress = ttk.Progressbar(phone, maximum=30)
        self.progress.pack(fill="x", pady=12)
        ttk.Label(phone, text="Teaching view only: a real second factor lives on a\nseparate device. This panel deliberately shows the code.\nA code changes every 30 seconds and can be used once.", justify="left").pack(anchor="w", pady=8)

        self.status = tk.StringVar(value="Ready. Create an account using a practice password.")
        self.status_label = ttk.Label(page, textvariable=self.status, wraplength=1020, padding=(0, 12))
        self.status_label.pack(fill="x")
        dashboard = ttk.LabelFrame(page, text="Authentication activity", padding=12)
        dashboard.pack(fill="both", expand=True)
        self.summary = tk.StringVar()
        ttk.Label(dashboard, textvariable=self.summary, style="Heading.TLabel").pack(anchor="w")
        ttk.Label(dashboard, text="Counts are individual checks, not complete login sessions. Password passed ≠ access granted.").pack(anchor="w", pady=(3, 8))
        table_frame = ttk.Frame(dashboard)
        table_frame.pack(fill="both", expand=True)
        fields = ("time", "username", "stage", "outcome", "detail")
        self.table = ttk.Treeview(table_frame, columns=fields, show="headings", height=6)
        for field, width in zip(fields, (115, 100, 100, 85, 460)):
            self.table.heading(field, text=field.title())
            self.table.column(field, width=width, minwidth=65)
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.table.tag_configure("Failure", foreground="#b42318")
        self.table.tag_configure("Success", foreground="#067647")
        footer = ttk.Frame(dashboard)
        footer.pack(fill="x", pady=(10, 0))
        ttk.Button(footer, text="Export activity CSV", command=self.export).pack(side="left")
        ttk.Button(footer, text="How it works", command=self.help).pack(side="right")
        self.refresh()
        self.tick()

    def _field(self, parent, label, variable, row, **kwargs):
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", pady=(3, 3))
        entry = ttk.Entry(parent, textvariable=variable, **kwargs)
        entry.grid(row=row + 1, column=0, sticky="ew")
        return entry

    def show_result(self, result):
        self.status.set(result.message)
        self.status_label.configure(foreground="#067647" if result.ok else "#b42318")
        self.refresh()

    def register(self):
        result = self.service.register(self.username.get(), self.password.get())
        if result.ok:
            self.selector.configure(values=list(self.service.users))
            self.device_user.set(self.username.get().strip())
        self.password.set("")
        self.show_result(result)

    def check_password(self):
        result = self.service.check_password(self.username.get(), self.password.get())
        self.password.set("")
        self.otp.set("")
        self.show_result(result)
        if result.ok:
            self.device_user.set(self.service.pending_user)
            self.otp_entry.focus_set()

    def verify(self):
        result = self.service.verify_otp(self.otp.get())
        self.otp.set("")
        self.show_result(result)

    def logout(self):
        self.service.logout()
        self.password.set("")
        self.otp.set("")
        self.status.set("Logged out. Begin again with the password step.")
        self.status_label.configure(foreground="#172b4d")
        self.refresh()

    def refresh(self):
        pending = self.service.pending_user is not None
        self.otp_entry.configure(state="normal" if pending else "disabled")
        self.verify_button.configure(state="normal" if pending else "disabled")
        if self.service.authenticated_user:
            self.state_text.set(f"ACCESS GRANTED  •  {self.service.authenticated_user}")
        elif pending:
            self.state_text.set("STEP 2  •  Password accepted — authenticator code required")
        else:
            self.state_text.set("STEP 1  •  Enter your username and password")
        events = self.service.events
        count = lambda outcome: sum(e.outcome == outcome for e in events)
        self.summary.set(f"Access granted: {count('Success')}     Failed checks: {count('Failure')}     Blocked checks: {count('Blocked')}     Password passed: {count('Passed')}")
        self.table.delete(*self.table.get_children())
        for event in reversed(events):
            self.table.insert("", "end", values=tuple(asdict(event).values()), tags=(event.outcome,))

    def tick(self):
        username = self.device_user.get()
        if username in self.service.users:
            code, remaining = self.service.simulator_code(username)
            self.code_text.set(f"{code[:3]} {code[3:]}")
            self.countdown.set(f"New code in {remaining} seconds")
            self.progress["value"] = remaining
        self.root.after(250, self.tick)

    def export(self):
        path = filedialog.asksaveasfilename(title="Export activity", defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as output:
                writer = csv.writer(output)
                writer.writerow(("Time (UTC)", "Username", "Stage", "Outcome", "Detail"))
                for event in self.service.events:
                    # User input must not become a spreadsheet formula on export.
                    writer.writerow(["'" + value if value.startswith(("=", "+", "-", "@", "\t", "\r")) else value for value in asdict(event).values()])
            self.status.set("Activity exported. Passwords, OTPs and secrets are never included.")
        except OSError as error:
            messagebox.showerror("Export failed", str(error))

    def help(self):
        messagebox.showinfo("How it works", "1. Create a practice account.\n2. Re-enter its password and check it.\n3. Type the code from the simulated device.\n4. Verify it to grant access.\n\nTry wrong passwords, wrong codes, code reuse and lockout.\nThree failed checks lock the account for 30 seconds.\nPassword approval expires after two minutes.\n\nPyOTP supplies TOTP; this project adds the login flow,\nsecurity rules, dashboard and tests. See docs for details.")


if __name__ == "__main__":
    root = tk.Tk()
    SimulatorApp(root)
    root.mainloop()
