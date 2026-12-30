import tkinter

button_values = [
    ["AC", "+/-", "%", "÷"], 
    ["7", "8", "9", "×"], 
    ["4", "5", "6", "-"],
    ["1", "2", "3", "+"],
    ["0", ".", "√", "="]
]

right_symbols = ["÷", "×", "-", "+", "="]
top_symbols = ["AC", "+/-", "%"]
bottom_symbols = ["√"]

row_count = len(button_values)  #5
column_count = len(button_values[0])  #4

color_light_gray = "#D4D4D2"
color_black = "#1C1C1C"
color_dark_gray = "#505050"
color_orange = "#FF9500"
color_white = "white"

#window setup
window = tkinter.Tk() #create the window
window.title("Calculator")
window.resizable(False, False)


frame = tkinter.Frame(window)
label = tkinter.Label(frame, text="0", font=('Arial', 45), background=color_black,
                      foreground=color_white, anchor="e", width=column_count)

label.grid(row=0, column=0, columnspan=column_count, sticky="we")

for row in range(row_count):
    for column in range(column_count):
        value = button_values[row][column]
        button = tkinter.Button(frame, text=value, font=("Arial", 30),
                                width=column_count-1, height=1,
                                command=lambda value=value: button_clicked(value))

        if value in top_symbols:
            button.config(foreground=color_black, background=color_light_gray)
        elif value in right_symbols:
            button.config(foreground=color_white, background=color_orange)
        else:
            button.config(foreground=color_white, background=color_dark_gray)    
        button.grid(row=row+1, column=column)

history = []
history_window = None
history_listbox = None
history_container = None

def refresh_history_listbox():
    if history_window is None or not history_window.winfo_exists() or history_container is None:
        return

    for child in history_container.winfo_children():
        child.destroy()

    if not history:
        tkinter.Label(
            history_container,
            text="No calculations yet",
            font=("Arial", 12),
            bg="#242424",
            fg="#8E8E93",
            pady=24,
        ).pack(fill="x")
        return

    for item in reversed(history):
        expr_part, result_part = (item.split("=", 1) + [""])[:2]
        row = tkinter.Frame(
            history_container,
            bg="#2C2C2E",
            highlightbackground="#3A3A3C",
            highlightthickness=1,
            padx=10,
            pady=8,
            cursor="hand2",
        )
        row.pack(fill="x", pady=(0, 6))

        expr_lbl = tkinter.Label(
            row,
            text=expr_part.strip(),
            font=("Arial", 10),
            bg="#2C2C2E",
            fg="#A1A1A6",
            anchor="e",
        )
        expr_lbl.pack(fill="x")

        res_lbl = tkinter.Label(
            row,
            text=f"= {result_part.strip()}" if result_part.strip() else item,
            font=("Arial", 15, "bold"),
            bg="#2C2C2E",
            fg="#FFFFFF",
            anchor="e",
        )
        res_lbl.pack(fill="x")

        def recall_value(val=result_part.strip()):
            global waiting_for_new_number
            if val and val != "Error":
                label["text"] = val
                waiting_for_new_number = False

        def on_enter(e, r=row, e_lbl=expr_lbl, r_lbl=res_lbl):
            for w in (r, e_lbl, r_lbl):
                w.configure(bg="#3A3A3C")

        def on_leave(e, r=row, e_lbl=expr_lbl, r_lbl=res_lbl):
            for w in (r, e_lbl, r_lbl):
                w.configure(bg="#2C2C2E")

        for widget in (row, expr_lbl, res_lbl):
            widget.bind("<Button-1>", lambda e, fn=recall_value: fn())
            widget.bind("<Enter>", on_enter)
            widget.bind("<Leave>", on_leave)

def open_history_window():
    global history_window, history_container

    if history_window is not None and history_window.winfo_exists():
        history_window.lift()
        history_window.focus_force()
        return

    win = tkinter.Toplevel(window)
    win.title("History")
    win.geometry("300x380")
    win.configure(bg="#1C1C1C")
    win.resizable(False, True)

    header = tkinter.Frame(win, bg="#1C1C1C", padx=12, pady=10)
    header.pack(fill="x")
    tkinter.Label(
        header,
        text="History",
        font=("Arial", 15, "bold"),
        bg="#1C1C1C",
        fg="#FFFFFF",
    ).pack(side="left")

    # Pack footer first so Clear stays visible at the bottom
    footer = tkinter.Frame(win, bg="#1C1C1C", padx=10, pady=8)
    footer.pack(fill="x", side="bottom")

    body = tkinter.Frame(win, bg="#242424")
    body.pack(fill="both", expand=True, padx=10, pady=(0, 6))

    canvas = tkinter.Canvas(body, bg="#242424", highlightthickness=0, bd=0)
    scrollbar = tkinter.Scrollbar(body, orient="vertical", command=canvas.yview)
    container = tkinter.Frame(canvas, bg="#242424", padx=8, pady=8)

    container.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all")),
    )
    canvas_window = canvas.create_window((0, 0), window=container, anchor="nw")
    canvas.bind(
        "<Configure>",
        lambda e: canvas.itemconfig(canvas_window, width=e.width),
    )
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    def _on_mousewheel(event):
        if not canvas.winfo_exists():
            return
        if event.num == 4:          # Linux scroll up
            canvas.yview_scroll(-1, "units")
        elif event.num == 5:        # Linux scroll down
            canvas.yview_scroll(1, "units")
        else:                       # Windows / macOS
            step = int(-1 * (event.delta / 120)) or (-1 if event.delta > 0 else 1)
            canvas.yview_scroll(step, "units")

    # Bind wheel while pointer is over the popup (and clean up on close)
    for target in (win, canvas, container):
        target.bind("<MouseWheel>", _on_mousewheel)
        target.bind("<Button-4>", _on_mousewheel)
        target.bind("<Button-5>", _on_mousewheel)

    history_window = win
    history_container = container
    refresh_history_listbox()

    def clear_history():
        history.clear()
        history_label["text"] = ""
        canvas.yview_moveto(0)
        refresh_history_listbox()

    tkinter.Button(
        footer,
        text="Clear",
        font=("Arial", 11, "bold"),
        bg="#FF9500",
        fg="#FFFFFF",
        activebackground="#E08300",
        activeforeground="#FFFFFF",
        relief="flat",
        bd=0,
        padx=18,
        pady=6,
        cursor="hand2",
        command=clear_history,
    ).pack(side="right")

    def on_close(event):
        global history_window, history_container
        if event.widget is win:
            history_window = None
            history_container = None

    win.bind("<Destroy>", on_close)
window.configure(background=color_black)

top_bar = tkinter.Frame(window, background=color_black)
top_bar.pack(fill="x")

tkinter.Button(
    top_bar,
    text="History",
    font=("Arial", 10),
    background=color_dark_gray,
    foreground=color_white,
    relief="flat",
    command=open_history_window,
    
).pack(side="left", padx=(8, 4), pady=4)

history_label = tkinter.Label(
    top_bar,
    text="",
    font=("Arial", 14),
    background=color_black,
    foreground="#A0A0A0",
    anchor="e",
    padx=10,
    pady=4,
)
history_label.pack(side="left", fill="x", expand=True)


frame.pack()

#A+B, A-B, A*B, A/B
A = "0"
operator = None
B = None
waiting_for_new_number = False

def clear_all():
    global A, B, operator, waiting_for_new_number
    A = "0"
    operator = None
    B = None
    waiting_for_new_number = False
def evaluate_current():
    global A, B, operator

    if A is None or operator is None:
        return None

    B = label["text"]
    try:
        numA = float(A)
        numB = float(B)
    except ValueError:
        label["text"] = "Error"
        clear_all()
        return None

    if operator == "+":
        result = numA + numB
    elif operator == "-":
        result = numA - numB
    elif operator == "×":
        result = numA * numB
    elif operator == "÷":
        if numB == 0:
            label["text"] = "Error"
            clear_all()
            return None
        result = numA / numB
    else:
        return None

    expr = f"{remove_zero_decimal(numA)} {operator} {remove_zero_decimal(numB)}"
    formatted = remove_zero_decimal(result)
    label["text"] = formatted
    record_history(f"{expr} = {formatted}")
    return formatted

def remove_zero_decimal(num):
    num = round(num, 3)
    if num % 1 == 0:
        return str(int(num))
    return f"{num:.3f}".rstrip("0").rstrip(".")

def record_history(entry):
    if not entry:
        return
    history_label["text"] = entry
    history.append(entry)
    refresh_history_listbox()

def button_clicked(value):
    global right_symbols, top_symbols, bottom_symbols, label, history_label, A, B, operator, waiting_for_new_number

    if value in right_symbols:
        if value == "=":
            if A is not None and operator is not None:
                evaluate_current()
                clear_all()

        elif value in "+-×÷":
            if operator is not None and not waiting_for_new_number:
                # Chain: evaluate previous pair first (e.g., 12 + 3 -> 15)
                result = evaluate_current()
                if result is None:
                    return
                A = result
            else:
                # First operator or switching operators before typing B (e.g., 12 + then -)
                A = label["text"]

            operator = value
            waiting_for_new_number = True

    elif value in top_symbols:
        if value == "AC":
            clear_all()
            label["text"] = "0"

        elif value == "+/-":
            try:
                num = float(label["text"])
            except ValueError:
                label["text"] = "Error"
                clear_all()
                return
            result = num * -1
            label["text"] = remove_zero_decimal(result)

        elif value == "%":
            try:
                num = float(label["text"])
            except ValueError:
                label["text"] = "Error"
                clear_all()
                return
            result = num / 100
            formatted = remove_zero_decimal(result)
            label["text"] = formatted
            record_history(f"{remove_zero_decimal(num)} % = {formatted}")

    elif value in bottom_symbols:
        if value == "√":
            try:
                num = float(label["text"])
            except ValueError:
                label["text"] = "Error"
                clear_all()
                return

            if num < 0:
                label["text"] = "Error"
                clear_all()
            else:
                result = num ** 0.5
                formatted = remove_zero_decimal(result)
                label["text"] = formatted
                record_history(f"√({remove_zero_decimal(num)}) = {formatted}")
                waiting_for_new_number = False

    else:  # digits or .
        if value == ".":
            if waiting_for_new_number:
                label["text"] = "0."
                waiting_for_new_number = False
            elif value not in label["text"]:
                label["text"] += value
        elif value in "0123456789":
            if label["text"] == "0" or waiting_for_new_number:
                label["text"] = value
                waiting_for_new_number = False
            else:
                label["text"] += value

#center the window
window.update() #update windows with new size dimension
window_width = window.winfo_width()
window_height = window.winfo_height()
screen_width = window.winfo_screenwidth()
screen_height = window.winfo_screenheight()

window_x = int((screen_width/2) - (window_width/2))
window_y = int((screen_height/2) - (window_height/2))

#format "(w)x(h)+(x)+(y)"
window.geometry(f"{window_width}x{window_height}+{window_x}+{window_y}")
window.mainloop()