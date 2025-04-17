import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from tkinter import Tk, filedialog
import io
import os


def read_file_sections(file_path):
    """
    Reads the entire file, splits the content by the delimiter (----)
    and returns a tuple (engine, list of pandas DataFrames) for each non-empty section.
    If the first section begins with "Engine:", it extracts the engine name, removes that line,
    and processes the remaining CSV content.
    """
    try:
        with open(file_path, "r") as f:
            content = f.read()
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
        return None, []

    # Split sections by lines containing "----"
    sections = [sec.strip() for sec in content.split("----") if sec.strip()]
    dfs = []
    engine = "Unknown"

    for idx, section in enumerate(sections):
        # Check if first line starts with "Engine:" and remove it, if present.
        lines = section.splitlines()
        if idx == 0 and lines[0].startswith("Engine:"):
            # Extract engine name from the first line.
            engine = lines[0].split("Engine:")[1].strip()
            # Use remaining lines for CSV data.
            csv_content = "\n".join(lines[1:])
        else:
            csv_content = section

        try:
            df = pd.read_csv(io.StringIO(csv_content))
            dfs.append(df)
        except Exception as e:
            print(f"Error processing a section in {file_path}: {e}")

    return engine, dfs


def main():
    # Hide the Tkinter root window.
    Tk().withdraw()

    # Let the user manually select .txt files.
    file_paths = filedialog.askopenfilenames(
        title="Select .txt files to plot",
        filetypes=[("Text files", "*.txt")]
    )

    if not file_paths:
        print("No files selected. Exiting.")
        return

    # Prepare a dictionary to collect dataframes for each of the six sections.
    # Keys 0-5: key 0 for IndexSizeBytes, key 1 for ConstructTimeNS, and keys 2-5 for the other metrics.
    data_by_section = {i: [] for i in range(6)}

    for file_path in file_paths:
        engine, dfs = read_file_sections(file_path)
        if len(dfs) < 5:
            print(f"Warning: File {os.path.basename(file_path)} does not contain all 5 sections.")
            continue

        # Section 0: IndexSizeBytes and ConstructTimeNS
        df0 = dfs[0]
        if 'IndexSizeBytes' in df0.columns and 'ConstructTimeNS' in df0.columns:
            data_by_section[0].append((engine, df0['IndexSizeBytes'].iloc[0]))
            data_by_section[1].append((engine, df0['ConstructTimeNS'].iloc[0]))
        else:
            print(f"Warning: Section 0 in {os.path.basename(file_path)} does not contain expected columns.")

        # Sections 1-4: Other metrics
        for i in range(1, 5):
            df = dfs[i]
            data_by_section[i + 1].append((engine, df))

    # Create a subplot grid for 6 plots (2 rows x 3 columns).
    fig, axs = plt.subplots(2, 3, figsize=(18, 10))
    axs = axs.flatten()

    # Plot IndexSizeBytes (Section 0)
    ax = axs[0]
    engines = [item[0] for item in data_by_section[0]]
    values = [item[1] for item in data_by_section[0]]
    ax.bar(engines, values, color='skyblue')
    ax.set_title("IndexSizeBytes")
    ax.set_ylabel("Bytes")
    ax.set_xticklabels(engines, rotation=45, ha='right')
    ax.grid(True)

    # Plot ConstructTimeNS (Section 1)
    ax = axs[1]
    engines = [item[0] for item in data_by_section[1]]
    values = [item[1] for item in data_by_section[1]]
    ax.bar(engines, values, color='lightgreen')
    ax.set_title("ConstructTimeNS")
    ax.set_ylabel("Nanoseconds")
    ax.set_xticklabels(engines, rotation=45, ha='right')
    ax.grid(True)

    # Plot remaining sections (Sections 2-5)
    for i in range(2, 6):
        ax = axs[i]
        if not data_by_section[i]:
            ax.set_title("No data for this section")
            continue
        for (engine, df) in data_by_section[i]:
            x_col = df.columns[0]
            y_col = df.columns[1]
            ax.plot(df[x_col], df[y_col], marker='o', linestyle='-', label=engine)
        ax.set_xlabel(x_col)
        ax.set_ylabel(y_col)
        ax.set_title(y_col)
        ax.legend()
        ax.grid(True)

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
