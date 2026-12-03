# Lab Manager

A desktop application that brings everyday molecular biology lab tasks into one place. It keeps a GMO experiment log in Excel, searches the lab chemical inventory, transforms DNA and RNA sequences, and gives one-click access to the online tools and shared lab folders the team uses every day.

Built in Python with a Tkinter graphical interface designed in Figma.

## Features

### GMO diary

A simple form for recording work with genetically modified organisms. Each entry is saved to an Excel file with the date, the person, the construct, the organism or cell line, the type of experiment and the storage method. The lab room is filled in automatically based on the experiment type, and the Excel file is created with the correct headers if it does not exist yet.

### Chemical search

Searches the lab chemical inventory (Excel) by Czech name, English name or CAS number across all sheets, and returns where the chemical is stored. The search ignores letter case, so "ethanol" also finds "Ethanol".

### Sequence tools

Reverse, complement or reverse complement any DNA or RNA sequence. The app detects automatically whether the input is DNA or RNA and warns about invalid bases or mixed DNA and RNA input.

### Quick links

One-click access to commonly used online tools.

- Tm calculators from Thermo Fisher and NEB
- ExPASy Translate
- Clustal Omega sequence alignment (EMBL-EBI)
- UniProt and The Human Protein Atlas
- Floreada for flow cytometry analysis

### Shared lab folders

Opens the shared protocol folder and the team calendar directly from the app, on Windows, macOS and Linux.

## Project structure

```
main.py               GUI and navigation between pages
gmo_logic.py          saving GMO diary entries to Excel
chemical_logic.py     loading and searching the chemical inventory
sequence_logic.py     DNA and RNA sequence transformations
lineages.txt          list of organisms and cell lines offered in the GMO form
constructs.txt        list of plasmid constructs offered in the GMO form
names.txt             list of lab members offered in the GMO form
Chemicals.xlsx        example chemical inventory
GMO_diary.xlsx        empty GMO diary template
images/               icons and backgrounds for the interface
shared/               example protocol and reagent folders
```

All files in this repository contain example data only.

## Installation

Requires Python 3.10 or newer. Using a virtual environment is recommended.

```bash
git clone https://github.com/Hunger1234/Lab-manager.git
cd Lab-manager
python3 -m venv .venv
source .venv/bin/activate        # on Windows use .venv\Scripts\activate
pip install -r requirements.txt
```

On macOS with Python installed through Homebrew, Tkinter may need to be installed separately with `brew install python-tk`.

## Usage

```bash
python main.py
```

To use the app with your own lab data, edit the lists in `lineages.txt`, `constructs.txt` and `names.txt`, replace `Chemicals.xlsx` with your own inventory (same column names), and point the folder paths in `main.py` to your shared lab drive.

## Built with

Python, Tkinter, pandas, openpyxl and Pillow. Interface designed in Figma.
