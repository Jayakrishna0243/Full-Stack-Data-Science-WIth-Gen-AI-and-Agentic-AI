
import qrcode
import os
import webbrowser
import urllib.parse
import tkinter as tk

from tkinter import filedialog, messagebox
from PIL import Image, ImageTk, ImageDraw, ImageFont


# ---------------- MAIN WINDOW ----------------

root = tk.Tk()
root.title("JAI QR Code Generator")
root.geometry("950x750")
root.minsize(850, 700)
root.configure(bg="#101B35")

qr_image = None
preview_image = None
saved_path = None


# ---------------- COLORS ----------------

BG = "#101B35"
PANEL = "#1B2A49"
ACCENT = "#38BDF8"
WHITE = "#FFFFFF"
MUTED = "#A9BCD8"


# ---------------- FUNCTIONS ----------------

def generate_qr():

    global qr_image, preview_image

    data = url_entry.get().strip()
    title = title_entry.get().strip()

    if not data:
        messagebox.showwarning("Missing Input", "Please enter text or URL.")
        return

    try:
        version = int(size_entry.get())

        if not 1 <= version <= 40:
            raise ValueError

    except ValueError:
        messagebox.showerror(
            "Invalid Size",
            "Enter a QR size between 1 and 40."
        )
        return

    try:
        qr = qrcode.QRCode(
            version=version,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=10,
            border=4
        )

        qr.add_data(data)
        qr.make(fit=True)

        qr_img = qr.make_image(
            fill_color="#10203A",
            back_color="white"
        ).convert("RGB")

        # Create branded image with title
        width, height = qr_img.size

        header_height = 85
        footer_height = 45

        final_img = Image.new(
            "RGB",
            (width, height + header_height + footer_height),
            "white"
        )

        draw = ImageDraw.Draw(final_img)

        try:
            font = ImageFont.truetype("arial.ttf", 28)
        except OSError:
            font = ImageFont.load_default()

        display_title = title if title else "JAI QR CODE"

        draw.text(
            (width // 2, 35),
            display_title,
            fill="#10203A",
            font=font,
            anchor="mm"
        )

        final_img.paste(qr_img, (0, header_height))

        try:
            footer_font = ImageFont.truetype("arial.ttf", 16)
        except OSError:
            footer_font = ImageFont.load_default()

        draw.text(
            (width // 2, height + header_height + 22),
            "Generated with JAI QR Code Generator",
            fill="#2563EB",
            font=footer_font,
            anchor="mm"
        )

        qr_image = final_img

        # Display preview
        preview = final_img.copy()
        preview.thumbnail((330, 330))

        preview_image = ImageTk.PhotoImage(preview)

        preview_label.config(
            image=preview_image,
            text=""
        )

        status_label.config(
            text="QR Code generated successfully!",
            fg="#4ADE80"
        )

    except Exception as e:
        messagebox.showerror("Error", str(e))


# ---------------- DOWNLOAD QR CODE ----------------

def download_qr():

    global saved_path

    if qr_image is None:
        messagebox.showwarning(
            "No QR Code",
            "Generate a QR code first."
        )
        return

    filename = title_entry.get().strip() or "JAI_QR_Code"

    path = filedialog.asksaveasfilename(
        defaultextension=".png",
        initialfile=filename + ".png",
        filetypes=[("PNG Image", "*.png")]
    )

    if path:
        try:
            qr_image.save(path)
            saved_path = path

            status_label.config(
                text="QR Code saved successfully!",
                fg="#4ADE80"
            )

            messagebox.showinfo(
                "Download Complete",
                f"QR Code saved at:\n{path}"
            )

        except Exception as e:
            messagebox.showerror("Save Error", str(e))


# ---------------- COPY TEXT / URL ----------------

def copy_link():

    data = url_entry.get().strip()

    if not data:
        messagebox.showwarning(
            "Empty URL",
            "Enter text or URL first."
        )
        return

    root.clipboard_clear()
    root.clipboard_append(data)
    root.update()

    messagebox.showinfo(
        "Copied",
        "Text / URL copied to clipboard!"
    )


# ---------------- SHARE QR CODE ----------------

def share_qr():

    if qr_image is None:
        messagebox.showwarning(
            "No QR Code",
            "Generate a QR code first."
        )
        return

    data = url_entry.get().strip()

    if not data:
        return

    message = (
        "Check out my QR Code!\n\n"
        + data
    )

    encoded_message = urllib.parse.quote(message)

    whatsapp_url = (
        "https://web.whatsapp.com/send?text="
        + encoded_message
    )

    webbrowser.open(whatsapp_url)

    messagebox.showinfo(
        "Share QR Code",
        "WhatsApp Web opened with your text/link.\n\n"
        "To share the QR image itself, first download it "
        "and attach the PNG in WhatsApp."
    )


# ---------------- OPEN SAVED IMAGE ----------------

def open_qr():

    global saved_path

    if not saved_path or not os.path.exists(saved_path):
        messagebox.showwarning(
            "File Not Found",
            "Please download the QR code first."
        )
        return

    os.startfile(saved_path)


# ---------------- HEADER ----------------

header = tk.Frame(root, bg=BG)
header.pack(fill="x", pady=20)

tk.Label(
    header,
    text="JAI QR CODE GENERATOR",
    font=("Arial", 25, "bold"),
    fg=ACCENT,
    bg=BG
).pack()

tk.Label(
    header,
    text="Create • Customize • Download • Share",
    font=("Arial", 11),
    fg=MUTED,
    bg=BG
).pack(pady=6)


# ---------------- MAIN CONTENT ----------------

main = tk.Frame(root, bg=BG)
main.pack(fill="both", expand=True, padx=35, pady=15)

left = tk.Frame(main, bg=PANEL, padx=25, pady=25)
left.pack(side="left", fill="both", expand=True, padx=(0, 15))

right = tk.Frame(main, bg=PANEL, padx=20, pady=25)
right.pack(side="right", fill="both", expand=True, padx=(15, 0))


# ---------------- INPUT FIELDS ----------------

def create_label(parent, text):
    tk.Label(
        parent,
        text=text,
        font=("Arial", 11, "bold"),
        bg=PANEL,
        fg=WHITE
    ).pack(anchor="w", pady=(12, 5))


def create_entry(parent, default=""):
    entry = tk.Entry(
        parent,
        font=("Arial", 12),
        bg="#F1F5F9",
        fg="#10203A",
        relief="flat"
    )
    entry.pack(fill="x", ipady=9)
    entry.insert(0, default)
    return entry


tk.Label(
    left,
    text="QR CODE DETAILS",
    font=("Arial", 16, "bold"),
    bg=PANEL,
    fg=ACCENT
).pack(anchor="w", pady=(0, 10))


create_label(left, "Enter Text / Website URL")
url_entry = create_entry(left)

create_label(left, "Enter QR Code Name / Title")
title_entry = create_entry(left, "JAI QR CODE")

create_label(left, "QR Code Size (1 - 40)")
size_entry = create_entry(left, "10")


# ---------------- GENERATE BUTTON ----------------

tk.Button(
    left,
    text="GENERATE QR CODE",
    command=generate_qr,
    font=("Arial", 12, "bold"),
    bg=ACCENT,
    fg="#10203A",
    relief="flat",
    cursor="hand2"
).pack(fill="x", pady=25, ipady=10)


# ---------------- ACTION BUTTONS ----------------

tk.Button(
    left,
    text="Download QR Code",
    command=download_qr,
    font=("Arial", 11, "bold"),
    bg="#2563EB",
    fg=WHITE,
    relief="flat",
    cursor="hand2"
).pack(fill="x", pady=6, ipady=8)

tk.Button(
    left,
    text="Copy Text / URL",
    command=copy_link,
    font=("Arial", 11, "bold"),
    bg="#0F766E",
    fg=WHITE,
    relief="flat",
    cursor="hand2"
).pack(fill="x", pady=6, ipady=8)

tk.Button(
    left,
    text="Share on WhatsApp",
    command=share_qr,
    font=("Arial", 11, "bold"),
    bg="#15803D",
    fg=WHITE,
    relief="flat",
    cursor="hand2"
).pack(fill="x", pady=6, ipady=8)

tk.Button(
    left,
    text="Open Downloaded QR",
    command=open_qr,
    font=("Arial", 11, "bold"),
    bg="#475569",
    fg=WHITE,
    relief="flat",
    cursor="hand2"
).pack(fill="x", pady=6, ipady=8)


# ---------------- QR PREVIEW ----------------

tk.Label(
    right,
    text="QR CODE PREVIEW",
    font=("Arial", 16, "bold"),
    bg=PANEL,
    fg=ACCENT
).pack(pady=(0, 15))

preview_label = tk.Label(
    right,
    text="Your QR Code\nwill appear here",
    font=("Arial", 14),
    bg="white",
    fg="#64748B",
    width=30,
    height=15
)

preview_label.pack(expand=True, fill="both", padx=5, pady=5)


# ---------------- STATUS ----------------

status_label = tk.Label(
    root,
    text="Ready to generate your QR Code!",
    font=("Arial", 10),
    bg=BG,
    fg=MUTED
)

status_label.pack(pady=12)


# ---------------- FOOTER ----------------

tk.Label(
    root,
    text="Developed by JAI | Python QR Code Generator",
    font=("Arial", 9),
    bg=BG,
    fg=MUTED
).pack(pady=(0, 15))


# ---------------- RUN APPLICATION ----------------

root.mainloop()
