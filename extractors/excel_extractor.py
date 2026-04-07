import pandas as pd

def extract_excel(file):
    text = ""

    try:
        df = pd.read_excel(file)

        # Add column names
        text += "Columns: " + ", ".join(df.columns) + "\n\n"

        # Add row-wise data
        for _, row in df.iterrows():
            row_text = ""
            for col in df.columns:
                row_text += f"{col}: {row[col]}, "
            text += row_text + "\n"

    except Exception as e:
        text = f"Error reading Excel: {str(e)}"

    return text