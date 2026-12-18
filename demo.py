#SecChat offline demo - birthdate -> login/register -> chatroom
#No network, no encryption, no file sending. Everything lives in memory.

import random
import tkinter as tk
from datetime import datetime

BG = "black"
GREEN = "green"

users = {}                      # username -> password (plain text, demo only)
BOTS = ["Alex", "Dino"]         # fake users so the chatroom isn't empty
BOT_LINES = [
    "hey!", "sounds good", "lol", "on it", "can you say that again?",
    "nice", "agreed", "give me a sec", "that works for me",
]

root = tk.Tk()
root.title("SecChat Demo")
root.geometry("950x550")
root.configure(bg=BG)

current_user = None
frame = None


def new_frame():
    global frame
    if frame is not None:
        frame.destroy()
    frame = tk.Frame(root, bg=BG)
    frame.pack(fill="both", expand=True)
    return frame


def title(parent):
    tk.Label(parent, text="SecChat", font=("Times New Roman", 36),
             bg=BG, fg=GREEN).pack(pady=(60, 20))


def field(parent, label, show=None):
    tk.Label(parent, text=label, bg=BG, fg="white", font=("Arial", 12)).pack()
    e = tk.Entry(parent, font=("Times New Roman", 16), width=28, bg="gray15",
                 fg="white", insertbackground="white", show=show)
    e.pack(pady=(0, 10))
    return e


def button(parent, text, cmd):
    return tk.Button(parent, text=text, padx=20, pady=8, bg=GREEN, fg="black", command=cmd)


# ---------- screen 1: birthdate ----------
def birthdate_screen():
    f = new_frame()
    title(f)
    dob = field(f, "Enter your birthdate (YYYY-MM-DD)")
    msg = tk.Label(f, text="", bg=BG, fg="red")
    msg.pack()

    def go(event=None):
        try:
            d = datetime.strptime(dob.get().strip(), "%Y-%m-%d")
            if d > datetime.now():
                raise ValueError
        except ValueError:
            msg.config(text="Use a valid past date like 2001-04-25")
            return
        login_screen()

    button(f, "Continue", go).pack(pady=10)
    dob.focus()
    root.bind("<Return>", go)


# ---------- screen 2: login / register ----------
def login_screen():
    f = new_frame()
    title(f)
    user = field(f, "Username")
    pw = field(f, "Password", show="*")
    msg = tk.Label(f, text="", bg=BG, fg="red")
    msg.pack()

    def do_login(event=None):
        u, p = user.get().strip(), pw.get()
        if users.get(u) == p and u:
            chat_screen(u)
        else:
            msg.config(fg="red", text="Login failed. Try again.")

    def do_register():
        u, p = user.get().strip(), pw.get()
        if not u or not p:
            msg.config(fg="red", text="Enter a username and password.")
        elif u in users or u in BOTS:
            msg.config(fg="red", text="Username already exists.")
        else:
            users[u] = p
            msg.config(fg="lightgreen", text="Registered! Now log in.")

    row = tk.Frame(f, bg=BG)
    row.pack(pady=10)
    button(row, "Login", do_login).pack(side="left", padx=5)
    button(row, "Register", do_register).pack(side="left", padx=5)
    user.focus()
    root.bind("<Return>", do_login)


# ---------- screen 3: chatroom ----------
def chat_screen(name):
    global current_user
    current_user = name
    f = new_frame()

    tk.Label(f, text="SecChat", font=("Times New Roman", 36), bg=BG,
             fg=GREEN).place(relx=1.0, x=-100, y=15, anchor="ne")

    chat = tk.Text(f, wrap="word", font=("Times New Roman", 14), bg=BG, fg="white",
                   state="disabled")
    chat.place(x=10, y=10, relwidth=0.60, relheight=0.80)

    entry = tk.Entry(f, font=("Times New Roman", 16), bg="gray15", fg="white",
                     insertbackground="white")
    entry.place(relx=0.0, rely=1.0, anchor="sw", x=10, y=-10, width=550, height=35)

    def say(text):
        chat.configure(state="normal")
        chat.insert("end", text + "\n")
        chat.configure(state="disabled")
        chat.see("end")

    def bot_reply(bot, private):
        prefix = f"[PM from {bot}] " if private else f"{bot}: "
        say(prefix + random.choice(BOT_LINES))

    def send(event=None):
        text = entry.get().strip()
        if not text:
            return
        entry.delete(0, "end")
        if text.startswith("/msg "):
            parts = text.split(" ", 2)
            if len(parts) < 3:
                return
            target, body = parts[1], parts[2]
            if target in BOTS:
                say(f"[PM to {target}] {body}")
                root.after(random.randint(600, 1500), bot_reply, target, True)
            else:
                say(f"User {target} not found.")
            return
        say(f"{name}: {text}")
        if random.random() < 0.7:
            root.after(random.randint(600, 1800), bot_reply, random.choice(BOTS), False)

    def pick(target):
        entry.delete(0, "end")
        entry.insert(0, f"/msg {target} ")
        entry.focus()
        say(f"--- Private Chat with {target} ---")

    def logout():
        global current_user
        current_user = None
        login_screen()

    tk.Button(f, text="Send", padx=20, pady=10, bg=GREEN, fg="black",
              command=send).place(relx=1.0, rely=1.0, anchor="se", x=-150, y=-10)
    tk.Button(f, text="Log out", padx=20, pady=10, bg=GREEN, fg="black",
              command=logout).place(relx=1.0, rely=1.0, anchor="se", x=-10, y=-10)

    side = tk.Frame(f, bg="gray10")
    side.place(relx=1.0, y=80, anchor="ne", width=180, height=350)
    tk.Label(side, text="ONLINE USERS", bg="gray10", fg=GREEN,
             font=("Arial", 12, "bold")).pack(pady=5)
    for n in [name] + BOTS:
        if n == name:
            tk.Label(side, text=f"{n} (you)", bg="gray10", fg="white",
                     font=("Arial", 10, "bold")).pack(fill="x", padx=5, pady=2)
        else:
            tk.Button(side, text=n, bg="gray25", fg="white", font=("Arial", 10, "bold"),
                      command=lambda t=n: pick(t)).pack(fill="x", padx=5, pady=2)

    say(f"[{name} joined]")
    for b in BOTS:
        say(f"[{b} is here]")
    root.bind("<Return>", send)
    entry.focus()


birthdate_screen()
root.mainloop()