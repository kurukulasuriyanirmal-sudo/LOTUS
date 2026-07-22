import pandas as pd

FILE = "data/Lotus_Project_Tracker.xlsx"


def get_tasks():

    df = pd.read_excel(
        FILE,
        sheet_name="02_Checklist"
    )

    return df.fillna("").to_dict(
        orient="records"
    )


def add_task(task):

    df = pd.read_excel(
        FILE,
        sheet_name="02_Checklist"
    )

    new_row = pd.DataFrame([task])

    df = pd.concat(
        [df, new_row],
        ignore_index=True
    )

    with pd.ExcelWriter(
        FILE,
        engine="openpyxl",
        mode="a",
        if_sheet_exists="replace"
    ) as writer:

        df.to_excel(
            writer,
            sheet_name="02_Checklist",
            index=False
        )

    return task


def update_task(task_id, status):

    df = pd.read_excel(
        FILE,
        sheet_name="02_Checklist"
    )

    if status == "Da fare":
        progress = 0

    elif status == "In corso":
        progress = 50

    elif status == "Bloccato":
        progress = 25

    elif status == "Completato":
        progress = 100

    else:
        progress = 0

    df.loc[df["ID"] == task_id, "Stato"] = status
    df.loc[df["ID"] == task_id, "%"] = progress

    df.to_excel(
        FILE,
        sheet_name="02_Checklist",
        index=False
    )

def delete_task(task_id):

    df = pd.read_excel(
        FILE,
        sheet_name="02_Checklist"
    )

    df = df[df["ID"] != task_id]

    with pd.ExcelWriter(
        FILE,
        engine="openpyxl",
        mode="a",
        if_sheet_exists="replace"
    ) as writer:

        df.to_excel(
            writer,
            sheet_name="02_Checklist",
            index=False
        )

    return {
        "deleted": task_id
    }


def get_gantt():

    df = pd.read_excel(
        FILE,
        sheet_name="02_Checklist"
    )

    result = []

    for _, row in df.iterrows():

        start = row.get("Data Inizio", "")
        end = row.get("Data Fine", "")
        progress = row.get("%", 0)

        if pd.isna(start):
            start = ""

        if pd.isna(end):
            end = ""

        if pd.isna(progress):
            progress = 0

        result.append({
            "id": row.get("ID", ""),
            "task": row.get("Attivita", ""),
            "start": str(start),
            "end": str(end),
            "progress": progress,
            "status": row.get("Stato", "")
        })

    return result