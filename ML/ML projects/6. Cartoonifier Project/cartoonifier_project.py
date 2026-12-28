
import cv2
import numpy as np
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import matplotlib.pyplot as plt
import os


# -------------------------------
# MAIN WINDOW
# -------------------------------

root = tk.Tk()
root.title("AI Cartoonify Studio")
root.geometry("850x650")
root.configure(bg="#172033")
root.resizable(True, True)

cartoon_result = None
image_stages = []
source_image = None


# -------------------------------
# HEADER
# -------------------------------

header = tk.Label(
    root,
    text="🎨 AI CARTOONIFY STUDIO",
    font=("Arial", 24, "bold"),
    bg="#172033",
    fg="#FFFFFF"
)
header.pack(pady=20)

subtitle = tk.Label(
    root,
    text="Turn your ordinary photos into amazing cartoons!",
    font=("Arial", 12),
    bg="#172033",
    fg="#AAB7D0"
)
subtitle.pack(pady=5)


# -------------------------------
# IMAGE DISPLAY AREA
# -------------------------------

image_frame = tk.Frame(
    root,
    bg="#26344F",
    bd=2,
    relief="ridge"
)
image_frame.pack(pady=20, padx=30, fill="both", expand=True)

image_label = tk.Label(
    image_frame,
    text="Upload an image or capture a photo using your camera",
    font=("Arial", 14),
    bg="#26344F",
    fg="white"
)
image_label.pack(expand=True)


# -------------------------------
# CARTOONIFY FUNCTION
# -------------------------------

def cartoonify(image):

    # Convert image to grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)

    # Apply median blur
    smooth = cv2.medianBlur(gray, 5)

    # Detect edges
    edges = cv2.adaptiveThreshold(
        smooth,
        255,
        cv2.ADAPTIVE_THRESH_MEAN_C,
        cv2.THRESH_BINARY,
        9,
        9
    )

    # Apply bilateral filter
    color = cv2.bilateralFilter(
        image,
        9,
        300,
        300
    )

    # Combine edges and smooth colors
    cartoon = cv2.bitwise_and(
        color,
        color,
        mask=edges
    )

    # Store all processing stages
    stages = [
        image,
        gray,
        smooth,
        edges,
        color,
        cartoon
    ]

    return cartoon, stages


# -------------------------------
# DISPLAY CARTOON IMAGE
# -------------------------------

def display_image(image):

    # Resize image for GUI display
    display = cv2.resize(image, (450, 350))

    # Convert NumPy array into PIL image
    pil_image = Image.fromarray(display)

    # Convert PIL image into Tkinter image
    photo = ImageTk.PhotoImage(pil_image)

    image_label.configure(
        image=photo,
        text=""
    )

    # Prevent image from being garbage collected
    image_label.image = photo


# -------------------------------
# PROCESS SELECTED IMAGE
# -------------------------------

def process_image(image):

    global cartoon_result, image_stages

    if image is None:
        messagebox.showerror(
            "Error",
            "Unable to read the image."
        )
        return

    # Generate cartoon
    cartoon_result, image_stages = cartoonify(image)

    # Display result
    display_image(cartoon_result)

    messagebox.showinfo(
        "Success",
        "Your image has been cartoonified!"
    )


# -------------------------------
# UPLOAD IMAGE
# -------------------------------

def upload_image():

    file_path = filedialog.askopenfilename(
        title="Select an Image",
        filetypes=[
            ("Image Files", "*.jpg *.jpeg *.png *.bmp")
        ]
    )

    if not file_path:
        return

    # Read image using OpenCV
    image = cv2.imread(file_path)

    if image is None:
        messagebox.showerror(
            "Error",
            "Cannot open the selected image."
        )
        return

    # Convert BGR to RGB
    image = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2RGB
    )

    global source_image
    source_image = file_path

    process_image(image)


# -------------------------------
# DIRECT CAMERA OPTION
# -------------------------------

def open_camera():

    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        messagebox.showerror(
            "Camera Error",
            "Unable to access your webcam."
        )
        return

    messagebox.showinfo(
        "Camera Instructions",
        "Press SPACE to capture your photo.\n"
        "Press ESC to cancel."
    )

    captured_image = None

    while True:

        ret, frame = camera.read()

        if not ret:
            break

        cv2.imshow(
            "Camera - Press SPACE to Capture",
            frame
        )

        key = cv2.waitKey(1) & 0xFF

        # Capture photo
        if key == 32:
            captured_image = frame.copy()
            break

        # Cancel camera
        elif key == 27:
            break

    camera.release()
    cv2.destroyAllWindows()

    if captured_image is not None:

        # Convert BGR to RGB
        captured_image = cv2.cvtColor(
            captured_image,
            cv2.COLOR_BGR2RGB
        )

        global source_image
        source_image = None

        process_image(captured_image)


# -------------------------------
# SHOW IMAGE PROCESSING STAGES
# -------------------------------

def show_stages():

    if not image_stages:
        messagebox.showwarning(
            "Warning",
            "Please upload or capture an image first."
        )
        return

    titles = [
        "Original Image",
        "Grayscale",
        "Median Blur",
        "Edge Detection",
        "Bilateral Filter",
        "Final Cartoon"
    ]

    fig, axes = plt.subplots(
        3,
        2,
        figsize=(10, 10)
    )

    for i, ax in enumerate(axes.flat):

        img = image_stages[i]

        if len(img.shape) == 2:
            ax.imshow(img, cmap="gray")
        else:
            ax.imshow(img)

        ax.set_title(titles[i])
        ax.axis("off")

    plt.tight_layout()
    plt.show()


# -------------------------------
# SAVE CARTOON IMAGE
# -------------------------------

def save_image():

    if cartoon_result is None:
        messagebox.showwarning(
            "Warning",
            "Please create a cartoon image first."
        )
        return

    save_path = filedialog.asksaveasfilename(
        title="Save Cartoon Image",
        defaultextension=".png",
        initialfile="cartoonified_image.png",
        filetypes=[
            ("PNG Image", "*.png"),
            ("JPEG Image", "*.jpg"),
            ("All Files", "*.*")
        ]
    )

    if not save_path:
        return

    # Convert RGB to BGR before saving
    success = cv2.imwrite(
        save_path,
        cv2.cvtColor(
            cartoon_result,
            cv2.COLOR_RGB2BGR
        )
    )

    if success:
        messagebox.showinfo(
            "Saved Successfully",
            f"Cartoon image saved at:\n{save_path}"
        )
    else:
        messagebox.showerror(
            "Save Error",
            "Unable to save the image."
        )


# -------------------------------
# BUTTON DESIGN
# -------------------------------

button_frame = tk.Frame(
    root,
    bg="#172033"
)
button_frame.pack(pady=20)


def create_button(text, command, color):

    return tk.Button(
        button_frame,
        text=text,
        command=command,
        font=("Arial", 11, "bold"),
        bg=color,
        fg="white",
        activebackground="#FFFFFF",
        activeforeground="#172033",
        padx=15,
        pady=12,
        relief="flat",
        cursor="hand2"
    )


upload_btn = create_button(
    "📁 Upload Image",
    upload_image,
    "#2878D0"
)
upload_btn.grid(row=0, column=0, padx=8, pady=8)

camera_btn = create_button(
    "📷 Open Camera",
    open_camera,
    "#168B75"
)
camera_btn.grid(row=0, column=1, padx=8, pady=8)

stages_btn = create_button(
    "🔍 View Stages",
    show_stages,
    "#8055B5"
)
stages_btn.grid(row=0, column=2, padx=8, pady=8)

save_btn = create_button(
    "💾 Save Cartoon",
    save_image,
    "#D17B27"
)
save_btn.grid(row=0, column=3, padx=8, pady=8)


# -------------------------------
# FOOTER
# -------------------------------

footer = tk.Label(
    root,
    text="Developed with Python | OpenCV | Tkinter",
    font=("Arial", 10),
    bg="#172033",
    fg="#AAB7D0"
)
footer.pack(pady=10)


# -------------------------------
# RUN APPLICATION
# -------------------------------

root.mainloop()
