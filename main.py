import os
import subprocess
import sys
import tempfile
from unittest import result
import urllib.request
import ctypes
import tkinter as tk
import tkinter.font as tkfont
import webbrowser
from datetime import datetime
from PIL import Image, ImageTk
from tkinter import ttk, messagebox
from gmo_logic import (
    LINEAGES_PATH,
    NAMES_PATH,
    LINEAGES_PATH,
    CONSTRUCTS_PATH,
    EXPERIMENT_TYPES,
    STORAGE_METHODS,
    load_lineages,
    load_names,
    load_constructs,
    append_gmo_entry_to_excel, 
)

from chemical_logic import Path, search_chemical
from tkinter import Tk, Label, Entry, Button
from sequence_logic import transform_sequence, SequenceError

# Pillow resampling compatibility
try:
    RESAMPLE = Image.Resampling.LANCZOS
except AttributeError:
    RESAMPLE = Image.ANTIALIAS

def open_folder(path):
    """Open the folder located at the given path."""
    if sys.platform == "win32":
        os.startfile(path)
    elif sys.platform == "darwin":
        subprocess.Popen(["open", path])
    else:
        subprocess.Popen(["xdg-open", path])

def ensure_aldrich():
    """Usage: Call ensure_aldrich() before creating labels that use font Aldrich."""
    root = tk.Tk()
    root.withdraw()
    try:
        if "Aldrich" in tkfont.families(root):
            root.destroy()
            return
    except Exception:
        # If we can't query families, continue to attempt install
        pass

    url = "https://github.com/google/fonts/raw/main/ofl/aldrich/Aldrich-Regular.ttf"
    path = os.path.join(tempfile.gettempdir(), "Aldrich-Regular.ttf")
    if not os.path.exists(path):
        urllib.request.urlretrieve(url, path)

    # Register font for this process on Windows (non-fatal)
    if os.name == "nt":
        try:
            FR_PRIVATE = 0x10
            ctypes.windll.gdi32.AddFontResourceExW(path, FR_PRIVATE, 0)
            HWND_BROADCAST = 0xFFFF
            WM_FONTCHANGE = 0x001D
            ctypes.windll.user32.SendMessageW(HWND_BROADCAST, WM_FONTCHANGE, 0, 0)
        except Exception:
            pass

    root.destroy()

class App(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Lab Application")
        self.geometry("720x550")
        self.configure(bg="#ffffff")
        self.shared_data = {}
       
        # Container that holds all pages
        container = tk.Frame(self, bg="#ffffff")
        container.pack(fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        # Dictionary of frames (pages)
        self.frames = {}

        for F in (
            StartPage, 
            PageOne, 
            PageTwo, 
            PageThree, 
            PageFour,
            PageFive,
            PageSix,
            PageSeven,
            ):
            frame = F(container, self)
            self.frames[F] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame(StartPage)

    def show_frame(self, page):
        frame = self.frames[page]
        frame.tkraise()

# ---- Start Page = Welcome ----
class StartPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#ffffff")

        # ---- Background Image ----
        image_path_1 = os.path.join(os.path.dirname(__file__), "images", "App_logo.png")
        try:
            image1 = Image.open(image_path_1)
            image1 = image1.resize((200, 200), RESAMPLE)
        except (FileNotFoundError, OSError):
            # Simple white placeholder if image missing
            image1 = Image.new("RGBA", (200, 200), (255, 255, 255, 255))
        self.tk_image_1 = ImageTk.PhotoImage(image1)
        bg_label_1 = tk.Label(self, image=self.tk_image_1, bg="#ffffff")
        bg_label_1.place(x=260, y=75)

        # ---- Lab logo Image ----
        image_path_2 = os.path.join(os.path.dirname(__file__), "images", "Lab_logo.png")
        try:
            image2 = Image.open(image_path_2)
            image2 = image2.resize((190, 79), RESAMPLE)
        except (FileNotFoundError, OSError):
            image2 = Image.new("RGBA", (190, 79), (255, 255, 255, 255))
        self.tk_image_2 = ImageTk.PhotoImage(image2)
        bg_label_2 = tk.Label(self, image=self.tk_image_2, bg="#ffffff")
        bg_label_2.place(x=511, y=451)

        # ---- Widgets ----
        tk.Label(self, text="Welcome" "\n" "to the Lab app",
                 font=("Aldrich", 36),
                 bg="#ffffff",
                 fg="#000000").place(x=250, y=290)

        # --- Launch Button ----
        launch_button_path = os.path.join(os.path.dirname(__file__), "images", "Launch.png")
        launch_button_img = Image.open(launch_button_path)
        launch_button_img = launch_button_img.resize((150, 50), RESAMPLE)
        self.launch_img = ImageTk.PhotoImage(launch_button_img)
        launch_button = tk.Label(
            self,
            image=self.launch_img,
            bg="#ffffff",
            cursor="hand2"
        )
        launch_button.place(x=285, y=401)
        launch_button.bind(
            "<Button-1>",
            lambda e: controller.show_frame(PageOne)
        )

# ---- Page One = App Page ----
class PageOne(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#ffffff")

        # ---- Aplication heading Image ----
        app_image_path = os.path.join(os.path.dirname(__file__), "images", "App_heading.png")
        try:
            image = Image.open(app_image_path)
            image = image.resize((217, 88), RESAMPLE)
        except (FileNotFoundError, OSError):
            image = Image.new("RGBA", (217, 88), (255, 255, 255, 255))
        self.tk_image = ImageTk.PhotoImage(image)
        heading_label = tk.Label(self, image=self.tk_image, bg="#ffffff")
        heading_label.place(x=252, y=50)

         # ---- Background app corner logo Image ----
        corner_app_image_path = os.path.join(os.path.dirname(__file__), "images", "App_logo.png")
        try:
            image = Image.open(corner_app_image_path)
            image = image.resize((100, 100), RESAMPLE)
        except (FileNotFoundError, OSError):
            image = Image.new("RGBA", (100, 100), (255, 255, 255, 255))
        self.tk_image_background = ImageTk.PhotoImage(image)
        bg_label = tk.Label(self, image=self.tk_image_background, bg="#ffffff")
        bg_label.place(x=10, y=441)

         # ---- TM calculator feature ----
        Tm_calc_button_path = os.path.join(os.path.dirname(__file__), "images", "Tm_calculator.png")
        tm_calc_image = Image.open(Tm_calc_button_path)
        tm_calc_image = tm_calc_image.resize((80, 103), RESAMPLE)
        self.tm_calc_img = ImageTk.PhotoImage(tm_calc_image)
        tm_calc_button = tk.Label(
            self,
            image=self.tm_calc_img,
            bg="#ffffff",
            cursor="hand2"
        )
        tm_calc_button.place(x=38, y=156)
        tm_calc_button.bind(
            "<Button-1>",
            lambda e: controller.show_frame(PageTwo)
        )

        # ---- Translate feature ----
        Translate_button_path = os.path.join(os.path.dirname(__file__), "images", "Translate.png")
        translate_image = Image.open(Translate_button_path)
        translate_image = translate_image.resize((80, 103), RESAMPLE)
        self.translate_img = ImageTk.PhotoImage(translate_image)
        translate_button = tk.Label(
            self,
            image=self.translate_img,
            bg="#ffffff",
            cursor="hand2"
        )
        translate_button.place(x=175, y=156)
        translate_button.bind(
            "<Button-1>",
            lambda e: webbrowser.open("https://web.expasy.org/translate/")
        )

        # ---- Seq._align feature ----
        Seq_align_button_path = os.path.join(os.path.dirname(__file__), "images", "Seq._align.png")
        seq_align_image = Image.open(Seq_align_button_path)
        seq_align_image = seq_align_image.resize((80, 103), RESAMPLE)
        self.seq_align_img = ImageTk.PhotoImage(seq_align_image)
        seq_align_button = tk.Label(
            self,
            image=self.seq_align_img,
            bg="#ffffff",
            cursor="hand2"
        )
        seq_align_button.place(x=312, y=156)
        seq_align_button.bind(
            "<Button-1>",
            lambda e: webbrowser.open("https://www.ebi.ac.uk/jdispatcher/msa/clustalo")
        )

        # ---- GMO Diary feature ----
        GMO_diary_button_path = os.path.join(os.path.dirname(__file__), "images", "GMO_diary.png")
        gmo_diary_image = Image.open(GMO_diary_button_path)
        gmo_diary_image = gmo_diary_image.resize((80, 103), RESAMPLE)
        self.gmo_diary_img = ImageTk.PhotoImage(gmo_diary_image)
        gmo_diary_button = tk.Label(
            self,
            image=self.gmo_diary_img,
            bg="#ffffff",
            cursor="hand2"
        )
        gmo_diary_button.place(x=449, y=156)
        gmo_diary_button.bind(
            "<Button-1>",
            lambda e: controller.show_frame(PageThree)
        )

         # ---- HPA feature ----
        HPA_button_path = os.path.join(os.path.dirname(__file__), "images", "The_Hunan_Protein_Atlas.png")
        hpa_image = Image.open(HPA_button_path)
        hpa_image = hpa_image.resize((80, 103), RESAMPLE)
        self.hpa_img = ImageTk.PhotoImage(hpa_image)
        hpa_button = tk.Label(
            self,
            image=self.hpa_img,
            bg="#ffffff",
            cursor="hand2"
        )
        hpa_button.place(x=586, y=156)
        hpa_button.bind(
            "<Button-1>",
            lambda e: webbrowser.open("https://www.proteinatlas.org")
        )

        # ---- Chemical feature ----
        Chemicals_button_path = os.path.join(os.path.dirname(__file__), "images", "Chemicals.png")
        chemicals_image = Image.open(Chemicals_button_path)
        chemicals_image = chemicals_image.resize((80, 103), RESAMPLE)
        self.chemicals_img = ImageTk.PhotoImage(chemicals_image)
        chemicals_button = tk.Label(
            self,
            image=self.chemicals_img,
            bg="#ffffff",
            cursor="hand2"
        )
        chemicals_button.place(x=38, y=293)
        chemicals_button.bind(
            "<Button-1>",
            lambda e: controller.show_frame(PageFour)
        )

        # ---- Uniprot feature----
        Uniprot_button_path = os.path.join(os.path.dirname(__file__), "images", "Uniprot.png")
        uniprot_image = Image.open(Uniprot_button_path)
        uniprot_image = uniprot_image.resize((80, 103), RESAMPLE)
        self.uniprot_img = ImageTk.PhotoImage(uniprot_image)
        uniprot_button = tk.Label(
            self,
            image=self.uniprot_img,
            bg="#ffffff",
            cursor="hand2"
        )
        uniprot_button.place(x=175, y=293)
        uniprot_button.bind(
            "<Button-1>",
            lambda e: webbrowser.open("https://www.uniprot.org/")
        )

        # ---- Protocol feature----
        Protocol_button_path = os.path.join(os.path.dirname(__file__), "images", "Protocols.png")
        protocol_image = Image.open(Protocol_button_path)
        protocol_image = protocol_image.resize((80, 103), RESAMPLE)
        self.protocol_img = ImageTk.PhotoImage(protocol_image)
        protocol_button = tk.Label(
            self,
            image=self.protocol_img,
            bg="#ffffff",
            cursor="hand2"
        )

        open_protocol_folder = open_folder
        protocol_button.place(x=312, y=293)
        protocol_button.bind(
            "<Button-1>",
            lambda e: open_protocol_folder(Path(__file__).parent / "shared" / "Protocols") # Change this path to the actual folder path where your protocols are stored
        )

        # ---- Absence feature----
        Absence_button_path = os.path.join(os.path.dirname(__file__), "images", "Leave_of_absence.png")
        absence_image = Image.open(Absence_button_path)
        absence_image = absence_image.resize((80, 103), RESAMPLE)
        self.absence_img = ImageTk.PhotoImage(absence_image)
        absence_button = tk.Label(
            self,
            image=self.absence_img,
            bg="#ffffff",
            cursor="hand2"
        )

        open_absence_folder = open_folder
        absence_button.place(x=449, y=293)
        absence_button.bind(
            "<Button-1>",
            lambda e: open_absence_folder(Path(__file__).parent / "shared" / "Leave of absence.xls") # Change this path to the actual folder path where your leave of absence data is stored
        )
        # ---- Reverse complement feature----
        Reverse_complement_button_path = os.path.join(os.path.dirname(__file__), "images", "Reverse_complement.png")
        reverse_complement_image = Image.open(Reverse_complement_button_path)
        reverse_complement_image = reverse_complement_image.resize((113, 103), RESAMPLE)
        self.reverse_complement_img = ImageTk.PhotoImage(reverse_complement_image)
        reverse_complement_button = tk.Label(
            self,
            image=self.reverse_complement_img,
            bg="#ffffff",
            cursor="hand2"
        )

        open_reverse_complement_folder = open_folder
        reverse_complement_button.place(x=569, y=293)
        reverse_complement_button.bind(
            "<Button-1>",
            lambda e: controller.show_frame(PageFive)
        )

        # ---- Rest. enzymes feature----
        Restriction_enzymes_button_path = os.path.join(os.path.dirname(__file__), "images", "Rest._enzymes.png")
        restriction_enzymes_image = Image.open(Restriction_enzymes_button_path)
        restriction_enzymes_image = restriction_enzymes_image.resize((80, 104), RESAMPLE)
        self.restriction_enzymes_img = ImageTk.PhotoImage(restriction_enzymes_image)
        restriction_enzymes_button = tk.Label(
            self,
            image=self.restriction_enzymes_img,
            bg="#ffffff",
            cursor="hand2"
        )

        open_restriction_enzymes_folder = open_folder
        restriction_enzymes_button.place(x=175, y=430)
        restriction_enzymes_button.bind(
            "<Button-1>",
            lambda e: open_restriction_enzymes_folder(Path(__file__).parent / "shared" / "Reagents") # Change this path to the actual folder path where your restriction enzymes data is stored
        )

        # ---- FlowJO anal. feature----
        FlowJO_analysis_button_path = os.path.join(os.path.dirname(__file__), "images", "Flow._cyto._analysys.png")
        flowjo_analysis_image = Image.open(FlowJO_analysis_button_path)
        flowjo_analysis_image = flowjo_analysis_image.resize((80, 104), RESAMPLE)
        self.flowjo_analysis_img = ImageTk.PhotoImage(flowjo_analysis_image)
        flowjo_analysis_button = tk.Label(
            self,
            image=self.flowjo_analysis_img,
            bg="#ffffff",
            cursor="hand2"
        )
        flowjo_analysis_button.place(x=312, y=430)
        flowjo_analysis_button.bind(
            "<Button-1>",
            lambda e: webbrowser.open("https://floreada.io")
        )

        # ---- Next app page feature----
        Next_app_page_button_path = os.path.join(os.path.dirname(__file__), "images", "Next_page.png")
        next_app_page_image = Image.open(Next_app_page_button_path)
        next_app_page_image = next_app_page_image.resize((80, 103), RESAMPLE)
        self.next_app_page_img = ImageTk.PhotoImage(next_app_page_image)
        next_app_page_button = tk.Label(
            self,
            image=self.next_app_page_img,
            bg="#ffffff",
            cursor="hand2"
        )
        next_app_page_button.place(x=449, y=430)
        next_app_page_button.bind(
            "<Button-1>",
            lambda e: controller.show_frame(PageSeven)
        )

# ---- Page Two = Tm Calculator Page ----
class PageTwo(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#ffffff")

        # ---- TM calculator backround Image ----
        tm_calc_bg_image_path = os.path.join(os.path.dirname(__file__), "images", "Tm_calculator_backround.png")
        try:
            image4 = Image.open(tm_calc_bg_image_path)
            image4 = image4.resize((258, 403), RESAMPLE)
        except (FileNotFoundError, OSError):
            image4 = Image.new("RGBA", (258, 403), (255, 255, 255, 255))            
        self.tm_calc_bg_img = ImageTk.PhotoImage(image4)
        bg_label4 = tk.Label(self, image=self.tm_calc_bg_img, bg="#ffffff")
        bg_label4.place(x=231, y=74)

        # ---- Background app corner logo Image ----
        corner_app_image_path = os.path.join(os.path.dirname(__file__), "images", "App_logo.png")
        try:
            image = Image.open(corner_app_image_path)
            image = image.resize((100, 100), RESAMPLE)
        except (FileNotFoundError, OSError):
            image = Image.new("RGBA", (100, 100), (255, 255, 255, 255))
        self.tk_image_background = ImageTk.PhotoImage(image)
        bg_label = tk.Label(self, image=self.tk_image_background, bg="#ffffff")
        bg_label.place(x=10, y=441)

        # ---- Return to the application menu button ----
        return_back_button_path = os.path.join(os.path.dirname(__file__), "images", "Return_back_image.png")
        return_back_image = Image.open(return_back_button_path)
        return_back_image = return_back_image.resize((98, 85), RESAMPLE)
        self.return_back_img = ImageTk.PhotoImage(return_back_image)
        return_back_button = tk.Label(
            self,
            image=self.return_back_img,
            bg="#ffffff",
            cursor="hand2"
        )
        return_back_button.place(x=612, y=461)
        return_back_button.bind(
            "<Button-1>",
            lambda e: controller.show_frame(PageOne)
        )

        # ---- ThermoFisher button ----
        thermo_fisher_button_path = os.path.join(os.path.dirname(__file__), "images", "Thermo.png")
        thermo_fisher_image = Image.open(thermo_fisher_button_path)
        thermo_fisher_image = thermo_fisher_image.resize((121, 121), RESAMPLE)
        self.thermo_fisher_img = ImageTk.PhotoImage(thermo_fisher_image)
        thermo_fisher_button = tk.Label(
            self,
            image=self.thermo_fisher_img,
            bg="#ffffff",
            cursor="hand2"
        )
        thermo_fisher_button.place(x=190, y=235)
        thermo_fisher_button.bind(
            "<Button-1>",
            lambda e: webbrowser.open("https://www.thermofisher.com/cz/en/home/brands/thermo-scientific/molecular-biology/molecular-biology-learning-center/molecular-biology-resource-library/thermo-scientific-web-tools/tm-calculator.html")
        )

        # ---- NEB button ----
        neb_button_path = os.path.join(os.path.dirname(__file__), "images", "NEB.png")
        neb_image = Image.open(neb_button_path)
        neb_image = neb_image.resize((121, 121), RESAMPLE)
        self.neb_img = ImageTk.PhotoImage(neb_image)
        neb_button = tk.Label(
            self,
            image=self.neb_img,
            bg="#ffffff",
            cursor="hand2"
        )
        neb_button.place(x=405, y=235)
        neb_button.bind(
            "<Button-1>",
            lambda e: webbrowser.open("https://tmcalculator.neb.com/#!/main")
        )

# ---- Page Three = GMO Diary Page ----
class PageThree(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#ffffff")

        # ---- Confirm and upload button ----
        confirm_upload_button_path = os.path.join(os.path.dirname(__file__), "images", "Confirm_forward_image.png")
        confirm_upload_image = Image.open(confirm_upload_button_path)
        confirm_upload_image = confirm_upload_image.resize((98, 85), RESAMPLE)
        self.confirm_upload_img = ImageTk.PhotoImage(confirm_upload_image)
        confirm_upload_button = tk.Label(
            self,
            image=self.confirm_upload_img,
            bg="#ffffff",
            cursor="hand2"
        )
        confirm_upload_button.place(x=311, y=461)
        confirm_upload_button.bind(
            "<Button-1>",
            lambda e: self.confirm_and_upload(controller)
        )

        # ---- GMO diary background Image ----
        gmo_diary_background_path = os.path.join(os.path.dirname(__file__), "images", "GMO_diary_logo.png")
        gmo_diary_background_image = Image.open(gmo_diary_background_path)
        gmo_diary_background_image = gmo_diary_background_image.resize((120, 120), RESAMPLE)
        self.gmo_diary_background_img = ImageTk.PhotoImage(gmo_diary_background_image)
        gmo_diary_background_label = tk.Label(
            self,
            image=self.gmo_diary_background_img,
            bg="#ffffff"
        )
        gmo_diary_background_label.place(x=300, y=62)

        # ---- Name pic ----
        name_pic_path = os.path.join(os.path.dirname(__file__), "images", "Group_17.png")
        name_image = Image.open(name_pic_path)
        name_image = name_image.resize((124, 38), RESAMPLE)
        self.name_img = ImageTk.PhotoImage(name_image)
        name_label = tk.Label(
            self,
            image=self.name_img,
            bg="#ffffff"
        )
        name_label.place(x=223, y=230) 

        # ---- Construct pic ----
        construct_pic_path = os.path.join(os.path.dirname(__file__), "images", "Group_18.png")
        construct_image = Image.open(construct_pic_path)
        construct_image = construct_image.resize((124, 38), RESAMPLE)
        self.construct_img = ImageTk.PhotoImage(construct_image)
        construct_label = tk.Label(
            self,
            image=self.construct_img,
            bg="#ffffff"
        )
        construct_label.place(x=223, y=275)

        # ---- Lineage pic ----
        construct_lineage_pic_path = os.path.join(os.path.dirname(__file__), "images", "Group_19.png")
        construct_lineage_image = Image.open(construct_lineage_pic_path)
        construct_lineage_image = construct_lineage_image.resize((168, 38), RESAMPLE)
        self.construct_lineage_img = ImageTk.PhotoImage(construct_lineage_image)
        construct_lineage_label = tk.Label(
            self,
            image=self.construct_lineage_img,
            bg="#ffffff"
        )
        construct_lineage_label.place(x=179, y=320)

        # ---- experiment type pic ----
        experiment_type_pic_path = os.path.join(os.path.dirname(__file__), "images", "Group_20.png")
        experiment_type_image = Image.open(experiment_type_pic_path)
        experiment_type_image = experiment_type_image.resize((192, 38), RESAMPLE)
        self.experiment_type_img = ImageTk.PhotoImage(experiment_type_image)
        experiment_type_label = tk.Label(
            self,
            image=self.experiment_type_img,
            bg="#ffffff"
        )
        experiment_type_label.place(x=155, y=365)

        # ---- storage method pic ----
        storage_method_pic_path = os.path.join(os.path.dirname(__file__), "images", "Group_21.png")
        storage_method_image = Image.open(storage_method_pic_path)
        storage_method_image = storage_method_image.resize((192, 38), RESAMPLE)
        self.storage_method_img = ImageTk.PhotoImage(storage_method_image)
        storage_method_label = tk.Label(
            self,
            image=self.storage_method_img,
            bg="#ffffff"
        )
        storage_method_label.place(x=155, y=410)


        # ---- Background app corner logo Image ----
        corner_app_image_path = os.path.join(os.path.dirname(__file__), "images", "App_logo.png")
        try:
            image = Image.open(corner_app_image_path)
            image = image.resize((100, 100), RESAMPLE)
        except (FileNotFoundError, OSError):
            image = Image.new("RGBA", (100, 100), (255, 255, 255, 255))
        self.tk_image_background = ImageTk.PhotoImage(image)
        bg_label = tk.Label(self, image=self.tk_image_background, bg="#ffffff")
        bg_label.place(x=10, y=441)

        # ---- Return to the application menu button ----
        return_back_button_path = os.path.join(os.path.dirname(__file__), "images", "Return_back_image.png")
        return_back_image = Image.open(return_back_button_path)
        return_back_image = return_back_image.resize((98, 85), RESAMPLE)
        self.return_back_img = ImageTk.PhotoImage(return_back_image)
        return_back_button = tk.Label(
            self,
            image=self.return_back_img,
            bg="#ffffff",
            cursor="hand2"
        )
        return_back_button.place(x=612, y=461)
        return_back_button.bind(
            "<Button-1>",
            lambda e: controller.show_frame(PageOne)
        )

         # ---- Name input ----
        self.name_entry = ttk.Combobox(
            self,
            values=list(load_names(NAMES_PATH)),
            width=20,
            font=("SF Compact Rounded", 20)
        )
        self.name_entry.place(x=370, y=233)

        # ---- Construct input ----
        self.construct_entry = ttk.Combobox(
            self,
            values=list(load_constructs(CONSTRUCTS_PATH)),
            width=20,
            font=("SF Compact Rounded", 20)
        )
        self.construct_entry.place(x=370, y=278)

        # ---- Volume input ----
        self.volume_entry = ttk.Entry(
            self,
            width=3,
            font=("SF Compact Rounded", 12)
        )
        self.volume_entry.place(x=660, y=327)

        # ---- Lineage input ----
        self.lineage_entry = ttk.Combobox(
            self, 
            values=list(load_lineages(LINEAGES_PATH)), 
            width=20,
            font=("SF Compact Rounded", 20)
        )
        self.lineage_entry.place(x=370, y=325)

        # ---- Experiment type input ----
        self.experiment_type_combo = ttk.Combobox(
            self, 
            values=list(EXPERIMENT_TYPES), 
            width=20, 
            font=("SF Compact Rounded", 20)
        )
        self.experiment_type_combo.place(x=370, y=370)

        # ---- Storage method input ----
        self.storage_method_combo = ttk.Combobox(
            self, 
            values=list(STORAGE_METHODS), 
            width=20, 
            font=("SF Compact Rounded", 20)
        )
        self.storage_method_combo.place(x=370, y=415)

    def confirm_and_upload(self, controller):
        name = self.name_entry.get()
        construct = self.construct_entry.get()
        organism = self.lineage_entry.get()
        experiment_type = self.experiment_type_combo.get()
        storage_method = self.storage_method_combo.get()
        # Call the function to append the entry to the Excel file
        append_gmo_entry_to_excel(
            name=name,
            construct=construct,
            organism=organism,
            experiment_type=experiment_type,
            custom_experiment_description="",
            storage_method=storage_method,
            VOLUME_ML_USER_INPUT=int(self.volume_entry.get()) if self.volume_entry.get() else None
        )

        # Show a confirmation message
        messagebox.showinfo("Success", "GMO entry has been uploaded successfully.")

        # Return to the main page
        controller.show_frame(PageOne)

# ---- Page Four = Chemicals Page ----
class PageFour(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#ffffff")

        # ---- Chemicals background logo Image ----
        chemicals_background_path = os.path.join(os.path.dirname(__file__), "images", "Chemicals_logo.png")
        chemicals_background_image = Image.open(chemicals_background_path)
        chemicals_background_image = chemicals_background_image.resize((120, 120), RESAMPLE)
        self.chemicals_background_img = ImageTk.PhotoImage(chemicals_background_image)
        chemicals_background_label = tk.Label(
            self,
            image=self.chemicals_background_img,
            bg="#ffffff"
        )
        chemicals_background_label.place(x=300, y=62)

        # ---- Chemical name [CZ] pic ----
        chemical_name_cz_pic_path = os.path.join(os.path.dirname(__file__), "images", "Group_27.png")
        chemical_name_cz_image = Image.open(chemical_name_cz_pic_path)
        chemical_name_cz_image = chemical_name_cz_image.resize((163, 38), RESAMPLE)
        self.chemical_name_cz_img = ImageTk.PhotoImage(chemical_name_cz_image)
        chemical_name_cz_label = tk.Label(
            self,
            image=self.chemical_name_cz_img,
            bg="#ffffff"
        )
        chemical_name_cz_label.place(x=184, y=230)

        # ---- Chemical name [EN] pic ----
        chemical_name_en_pic_path = os.path.join(os.path.dirname(__file__), "images", "Group_36.png")
        chemical_name_en_image = Image.open(chemical_name_en_pic_path)
        chemical_name_en_image = chemical_name_en_image.resize((163, 38), RESAMPLE)
        self.chemical_name_en_img = ImageTk.PhotoImage(chemical_name_en_image)
        chemical_name_en_label = tk.Label(
            self,
            image=self.chemical_name_en_img,
            bg="#ffffff"
        )
        chemical_name_en_label.place(x=184, y=275)

        # ---- Chemical CAS NO. pic ----
        chemical_cas_no_pic_path = os.path.join(os.path.dirname(__file__), "images", "Group_28.png")
        chemical_cas_no_image = Image.open(chemical_cas_no_pic_path)
        chemical_cas_no_image = chemical_cas_no_image.resize((124, 38), RESAMPLE)
        self.chemical_cas_no_img = ImageTk.PhotoImage(chemical_cas_no_image)
        chemical_cas_no_label = tk.Label(
            self,
            image=self.chemical_cas_no_img,
            bg="#ffffff"
        )
        chemical_cas_no_label.place(x=223, y=320)

        # ---- Background app corner logo Image ----
        corner_app_image_path = os.path.join(os.path.dirname(__file__), "images", "App_logo.png")
        try:
            image = Image.open(corner_app_image_path)
            image = image.resize((100, 100), RESAMPLE)
        except (FileNotFoundError, OSError):
            image = Image.new("RGBA", (100, 100), (255, 255, 255, 255))
        self.tk_image_background = ImageTk.PhotoImage(image)
        bg_label = tk.Label(self, image=self.tk_image_background, bg="#ffffff")
        bg_label.place(x=10, y=441)

        # ---- Return to the application menu button ----
        return_back_button_path = os.path.join(os.path.dirname(__file__), "images", "Return_back_image.png")
        return_back_image = Image.open(return_back_button_path)
        return_back_image = return_back_image.resize((98, 85), RESAMPLE)
        self.return_back_img = ImageTk.PhotoImage(return_back_image)
        return_back_button = tk.Label(
            self,
            image=self.return_back_img,
            bg="#ffffff",
            cursor="hand2"
        )
        return_back_button.place(x=612, y=461)
        return_back_button.bind(
            "<Button-1>",
            lambda e: controller.show_frame(PageOne)
        )
        # ---- Search chemicals button ----
        search_chemicals_button_path = os.path.join(os.path.dirname(__file__), "images", "Search.png")
        search_chemicals_image = Image.open(search_chemicals_button_path)
        search_chemicals_image = search_chemicals_image.resize((98, 85), RESAMPLE)
        self.search_chemicals_img = ImageTk.PhotoImage(search_chemicals_image)
        search_chemicals_button = tk.Label(
            self,
            image=self.search_chemicals_img,
            bg="#ffffff",
            cursor="hand2"
        )
        search_chemicals_button.place(x=312, y=461) # musím upravit –> tohle bude hledat chemikálii v databázi
        search_chemicals_button.bind(               # musím upravit –> tohle bude hledat chemikálii v databázi
            "<Button-1>",                           # musím upravit –> tohle bude hledat chemikálii v databázi
            lambda e: on_search()                   # musím upravit –> tohle bude hledat chemikálii v databázi
        )
        # ---- Chemical logic ----
        # ---- CZ chemical entry input ----
        self.CZ_chem_entry = tk.Entry(self, width=10, font=("SF Compact Rounded", 20))
        self.CZ_chem_entry.place(x=370, y=233)

        # ---- EN chemical entry input ----
        self.EN_chem_entry = tk.Entry(self, width=10, font=("SF Compact Rounded", 20))
        self.EN_chem_entry.place(x=370, y=278)

        # ---- CAS NO. chemical entry input ----
        self.CAS_NO_chem_entry = tk.Entry(self, width=10, font=("SF Compact Rounded", 20))
        self.CAS_NO_chem_entry.place(x=370, y=323)


        # Function to call chemical search
        def on_search():
            query = self.CZ_chem_entry.get().strip() or self.EN_chem_entry.get().strip() or self.CAS_NO_chem_entry.get().strip()
            if not query:
                messagebox.showwarning("Input required", "Please enter a chemical name or CAS.")
                return
              # Call the logic function
            result = search_chemical(
                query=query,
                xls_path=Path(__file__).parent / "Chemicals.xlsx"
            )
            if not result["found"]:
                messagebox.showinfo("Result", f"Chemical '{query}' NOT found in database.")
            else:
                msg = ""
                for m in result["matches"]:
                    msg += (
                        f"Sheet: {m['sheet']}\n"
                        f"Location: {m['location']}\n"
                        f"EN: {m['chemical_en']}\n"
                        f"CZ: {m['chemical_cz']}\n"
                        f"CAS: {m['cas']}\n\n"
                    )
                messagebox.showinfo("Chemical found", msg)

# ---- Page Five = Reverse complement input ----
class PageFive(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#ffffff")

        # ---- Background app corner logo Image ----
        corner_app_image_path = os.path.join(os.path.dirname(__file__), "images", "App_logo.png")
        try:
            image = Image.open(corner_app_image_path)
            image = image.resize((100, 100), RESAMPLE)
        except (FileNotFoundError, OSError):
            image = Image.new("RGBA", (100, 100), (255, 255, 255, 255))
        self.tk_image_background = ImageTk.PhotoImage(image)
        bg_label = tk.Label(self, image=self.tk_image_background, bg="#ffffff")
        bg_label.place(x=10, y=441)

        # ---- Return to the application menu button ----
        return_back_button_path = os.path.join(os.path.dirname(__file__), "images", "Return_back_image.png")
        return_back_image = Image.open(return_back_button_path)
        return_back_image = return_back_image.resize((98, 85), RESAMPLE)
        self.return_back_img = ImageTk.PhotoImage(return_back_image)
        return_back_button = tk.Label(
            self,
            image=self.return_back_img,
            bg="#ffffff",
            cursor="hand2"
        )
        return_back_button.place(x=612, y=461)
        return_back_button.bind(
            "<Button-1>",
            lambda e: controller.show_frame(PageOne)
        )

        # ---- Reverse complement background logo Image ----
        reverse_complement_back_path = os.path.join(os.path.dirname(__file__), "images", "Reverse_complement_logo.png")
        reverse_complement_back_image = Image.open(reverse_complement_back_path)
        reverse_complement_back_image = reverse_complement_back_image.resize((120, 120), RESAMPLE)
        self.reverse_complement_back_img = ImageTk.PhotoImage(reverse_complement_back_image)
        reverse_complement_back_label = tk.Label(
            self,
            image=self.reverse_complement_back_img,
            bg="#ffffff"
        )
        reverse_complement_back_label.place(x=300, y=62)

        # ---- Sequence input logo ----
        sequence_input_pic_path = os.path.join(os.path.dirname(__file__), "images", "Group_38.png")
        sequence_input_image = Image.open(sequence_input_pic_path)
        sequence_input_image = sequence_input_image.resize((163, 38), RESAMPLE)
        self.sequence_input_img = ImageTk.PhotoImage(sequence_input_image)
        sequence_input_label = tk.Label(
            self,
            image=self.sequence_input_img,
            bg="#ffffff"
        )
        sequence_input_label.place(x=278, y=230)

        # ---- Select image ----
        select_image_path = os.path.join(os.path.dirname(__file__), "images", "Group_39.png")
        select_image = Image.open(select_image_path)
        select_image = select_image.resize((163, 38), RESAMPLE)
        self.select_img = ImageTk.PhotoImage(select_image)
        select_label = tk.Label(
            self,
            image=self.select_img,
            bg="#ffffff"
        )
        select_label.place(x=205, y=369)

        # ---- Sequence input text box ----
        self.sequence_entry = tk.Text(
            self,
            width=50,
            height=6,
            font=("SF Compact Rounded", 10)
        )
        self.sequence_entry.place(relx=0.5, y=282, anchor="n")

        # ---- Mode selection ----
        self.mode_var = tk.StringVar(value="reverse_complement")
        self.mode_box = ttk.Combobox(
            self,
            textvariable=self.mode_var,
            state="readonly",
            values=["reverse", "complement", "reverse_complement"],
            width=15,
            font=("SF Compact Rounded", 12) 
        )
        self.mode_box.place(x=380, y=378)


        # ---- Confirm and run button ----
        confirm_upload_button_path = os.path.join(os.path.dirname(__file__), "images", "Confirm_forward_image.png")
        confirm_upload_image = Image.open(confirm_upload_button_path)
        confirm_upload_image = confirm_upload_image.resize((98, 85), RESAMPLE)
        self.confirm_upload_img = ImageTk.PhotoImage(confirm_upload_image)
        confirm_upload_button = tk.Label(
            self,
            image=self.confirm_upload_img,
            bg="#ffffff",
            cursor="hand2"
        )
        confirm_upload_button.place(x=311, y=461)
        confirm_upload_button.bind(
            "<Button-1>",
            lambda e: self.run(controller)
        )

    def run(self, controller):
        try:
            seq = self.sequence_entry.get("1.0", "end-1c")
            mode = self.mode_var.get()

            result, seq_type = transform_sequence(seq, mode)

            controller.shared_data["result"] = result
            controller.shared_data["seq_type"] = seq_type
            controller.shared_data["mode"] = mode

            controller.show_frame(PageSix)

        except SequenceError as e:
            messagebox.showerror("Sequence error", str(e))


# ---- Page Six = Reverse complement output ----
class PageSix(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#ffffff")
        
        # ---- Reverse complement background logo Image ----
        reverse_complement_back_path = os.path.join(os.path.dirname(__file__), "images", "Reverse_complement_logo.png")
        reverse_complement_back_image = Image.open(reverse_complement_back_path)
        reverse_complement_back_image = reverse_complement_back_image.resize((120, 120), RESAMPLE)
        self.reverse_complement_back_img = ImageTk.PhotoImage(reverse_complement_back_image)
        reverse_complement_back_label = tk.Label(
            self,
            image=self.reverse_complement_back_img,
            bg="#ffffff"
        )
        reverse_complement_back_label.place(x=300, y=62)

        # ---- Sequence output logo ----
        sequence_input_pic_path = os.path.join(os.path.dirname(__file__), "images", "Group_44.png")
        sequence_input_image = Image.open(sequence_input_pic_path)
        sequence_input_image = sequence_input_image.resize((163, 38), RESAMPLE)
        self.sequence_input_img = ImageTk.PhotoImage(sequence_input_image)
        sequence_input_label = tk.Label(
            self,
            image=self.sequence_input_img,
            bg="#ffffff"
        )
        sequence_input_label.place(x=278, y=230)

        # ---- Background app corner logo Image ----
        corner_app_image_path = os.path.join(os.path.dirname(__file__), "images", "App_logo.png")
        try:
            image = Image.open(corner_app_image_path)
            image = image.resize((100, 100), RESAMPLE)
        except (FileNotFoundError, OSError):
            image = Image.new("RGBA", (100, 100), (255, 255, 255, 255))
        self.tk_image_background = ImageTk.PhotoImage(image)
        bg_label = tk.Label(self, image=self.tk_image_background, bg="#ffffff")
        bg_label.place(x=10, y=441)

        # ---- Return to the application menu button ----
        return_back_button_path = os.path.join(os.path.dirname(__file__), "images", "Return_back_image.png")
        return_back_image = Image.open(return_back_button_path)
        return_back_image = return_back_image.resize((98, 85), RESAMPLE)
        self.return_back_img = ImageTk.PhotoImage(return_back_image)
        return_back_button = tk.Label(
            self,
            image=self.return_back_img,
            bg="#ffffff",
            cursor="hand2"
        )
        return_back_button.place(x=612, y=461)
        return_back_button.bind(
            "<Button-1>",
            lambda e: controller.show_frame(PageOne)
        )

        self.title_label = tk.Label(
            self,
            font=("SF Compact Rounded",20),
            bg="#ffffff"
            )
        self.title_label.pack(pady=10)
        self.title_label.place(relx=0.5, y=370, anchor="n")

        self.result_box = tk.Text(
            self,
            width=60,
            height=6,
            font=("SF Compact Rounded", 9),
            state="disabled",
        )
        self.result_box.pack()
        self.result_box.place(relx=0.5, y=282, anchor="n")
        
        #---- Back button ----
        back_button_image_path = os.path.join(os.path.dirname(__file__), "images", "Back.png")
        back_button_image = Image.open(back_button_image_path)
        back_button_image = back_button_image.resize((98, 85), RESAMPLE)
        self.back_button_img = ImageTk.PhotoImage(back_button_image)
        back_button_image = tk.Label(
            self,
            image=self.back_button_img,
            bg="#ffffff",
            cursor="hand2"
        )
        back_button_image.place(x=311, y=461)
        back_button_image.bind(
            "<Button-1>",
            lambda e: controller.show_frame(PageFive)
        )

    def tkraise(self):
        super().tkraise()
        self.update_content()

    def update_content(self):
        app = self.master.master

        result = app.shared_data.get("result", "")
        seq_type = app.shared_data.get("seq_type", "")
        mode = app.shared_data.get("mode", "")

        self.title_label.config(
            text=f"Result ({mode.replace('_', ' ').title()} – {seq_type})"
        )

        self.result_box.config(state="normal")
        self.result_box.delete("1.0", "end")
        self.result_box.insert("1.0", result)
        self.result_box.config(state="disabled")

# ---- Page Seven = second app page ----
class PageSeven(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#ffffff")

        # ---- Aplication heading Image ----
        app_image_path = os.path.join(os.path.dirname(__file__), "images", "App_heading.png")
        try:
            image = Image.open(app_image_path)
            image = image.resize((217, 88), RESAMPLE)
        except (FileNotFoundError, OSError):
            image = Image.new("RGBA", (217, 88), (255, 255, 255, 255))
        self.tk_image = ImageTk.PhotoImage(image)
        heading_label = tk.Label(self, image=self.tk_image, bg="#ffffff")
        heading_label.place(x=252, y=50)

        # ---- Background app corner logo Image ----
        corner_app_image_path = os.path.join(os.path.dirname(__file__), "images", "App_logo.png")
        try:
            image = Image.open(corner_app_image_path)
            image = image.resize((100, 100), RESAMPLE)
        except (FileNotFoundError, OSError):
            image = Image.new("RGBA", (100, 100), (255, 255, 255, 255))
        self.tk_image_background = ImageTk.PhotoImage(image)
        bg_label = tk.Label(self, image=self.tk_image_background, bg="#ffffff")
        bg_label.place(x=10, y=441)

        # ---- previous page feature ----
        previous_page_button_path = os.path.join(os.path.dirname(__file__), "images", "Previous_page.png")
        previous_page_image = Image.open(previous_page_button_path)
        previous_page_image = previous_page_image.resize((80, 103), RESAMPLE)
        self.previous_page_img = ImageTk.PhotoImage(previous_page_image)
        previous_page_button = tk.Label(
            self,
            image=self.previous_page_img,
            bg="#ffffff",
            cursor="hand2"
        )
        previous_page_button.place(x=312, y=430)
        previous_page_button.bind(
            "<Button-1>",
            lambda e: controller.show_frame(PageOne)
        )

if __name__ == "__main__":
    app = App()
    app.mainloop()