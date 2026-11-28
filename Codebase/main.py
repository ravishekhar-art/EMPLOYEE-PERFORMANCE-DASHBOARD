"""
PS No. 80 - Employee Performance Dashboard
Run: python main.py
Required packages: pandas, matplotlib
"""

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

CSV_FILE = Path(__file__).with_name("employees.csv")
REQUIRED_COLUMNS = ["Name", "Department", "Rating", "Projects"]


def load_data():
    """Load and validate employee data; skip rows with invalid ratings."""
    try:
        df = pd.read_csv(CSV_FILE)
    except FileNotFoundError:
        print(f"Error: {CSV_FILE.name} not found. Keep it in the same folder as main.py.")
        return pd.DataFrame(columns=REQUIRED_COLUMNS)
    except Exception as exc:
        print(f"Could not read CSV file: {exc}")
        return pd.DataFrame(columns=REQUIRED_COLUMNS)

    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        print("CSV is missing required column(s): " + ", ".join(missing))
        return pd.DataFrame(columns=REQUIRED_COLUMNS)

    df = df[REQUIRED_COLUMNS].copy()
    df["Rating"] = pd.to_numeric(df["Rating"], errors="coerce")
    df["Projects"] = pd.to_numeric(df["Projects"], errors="coerce")

    valid = (
        df["Name"].notna()
        & df["Department"].notna()
        & df["Rating"].between(1, 5)
        & df["Projects"].notna()
        & (df["Projects"] >= 0)
    )
    invalid_rows = int((~valid).sum())
    if invalid_rows:
        print(f"Invalid data found: {invalid_rows} row(s) skipped. "
              "Rating must be between 1 and 5; projects must be 0 or more.")

    df = df.loc[valid].copy()
    df["Name"] = df["Name"].astype(str).str.strip()
    df["Department"] = df["Department"].astype(str).str.strip()
    df = df[(df["Name"] != "") & (df["Department"] != "")]
    df["Projects"] = df["Projects"].astype(int)
    return df


def performance_category(rating):
    if rating >= 4.5:
        return "Outstanding"
    if rating >= 3.5:
        return "Good"
    if rating >= 2.5:
        return "Average"
    return "Needs Improvement"


def department_averages(df):
    if df.empty:
        print("No valid employee records available.")
        return
    result = df.groupby("Department")["Rating"].mean().sort_index()
    print("\nDepartment-wise Average Rating")
    for department, average in result.items():
        print(f"{department}: {average:.2f}")
    result.plot(kind="bar", color="skyblue", edgecolor="black")
    plt.title("Average Rating by Department")
    plt.xlabel("Department")
    plt.ylabel("Average Rating")
    plt.ylim(0, 5)
    plt.tight_layout()
    plt.show()


def show_top_performer(df):
    if df.empty:
        print("No valid employee records available.")
        return
    top = df.loc[df["Rating"].idxmax()]
    category = performance_category(top["Rating"])
    print(f"\nTop performer: {top['Name']} ({top['Department']}) | "
          f"Rating: {top['Rating']:.1f} | Category: {category}")


def show_categories(df):
    if df.empty:
        print("No valid employee records available.")
        return
    data = df.copy()
    data["Category"] = data["Rating"].apply(performance_category)
    order = ["Outstanding", "Good", "Average", "Needs Improvement"]
    counts = data["Category"].value_counts().reindex(order, fill_value=0)
    print("\nEmployee Performance Categories")
    for category, count in counts.items():
        names = data.loc[data["Category"] == category, "Name"].tolist()
        if names:
            print(f"{category}: {count} ({', '.join(names)})")
        else:
            print(f"{category}: {count}")
    counts = counts[counts > 0]
    if not counts.empty:
        counts.plot(kind="pie", autopct="%1.1f%%", startangle=90)
        plt.title("Employee Performance Categories")
        plt.ylabel("")
        plt.tight_layout()
        plt.show()


def projects_by_department(df):
    if df.empty:
        print("No valid employee records available.")
        return
    totals = df.groupby("Department")["Projects"].sum().sort_index()
    print("\nTotal Projects per Department")
    for department, total in totals.items():
        print(f"{department}: {total}")
    totals.plot(kind="bar", color="orange", edgecolor="black")
    plt.title("Projects per Department")
    plt.xlabel("Department")
    plt.ylabel("Total Projects")
    plt.tight_layout()
    plt.show()


def show_both_charts(df):
    if df.empty:
        print("No valid employee records available.")
        return
    averages = df.groupby("Department")["Rating"].mean().sort_index()
    category_counts = (
        df["Rating"].apply(performance_category)
        .value_counts()
        .reindex(["Outstanding", "Good", "Average", "Needs Improvement"], fill_value=0)
    )
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    averages.plot(kind="bar", ax=axes[0], color="skyblue", edgecolor="black")
    axes[0].set_title("Average Rating by Department")
    axes[0].set_xlabel("Department")
    axes[0].set_ylabel("Average Rating")
    axes[0].set_ylim(0, 5)
    nonzero = category_counts[category_counts > 0]
    if not nonzero.empty:
        nonzero.plot(kind="pie", autopct="%1.1f%%", ax=axes[1], startangle=90)
    axes[1].set_title("Performance Category Distribution")
    axes[1].set_ylabel("")
    plt.tight_layout()
    plt.show()


def main():
    print("=" * 55)
    print("       EMPLOYEE PERFORMANCE DASHBOARD - PS NO. 80")
    print("=" * 55)
    df = load_data()
    if df.empty:
        print("No valid data to display. Check employees.csv.")
        return

    while True:
        print("\nMENU")
        print("1. Department-wise average rating")
        print("2. Top performer")
        print("3. Employee performance categories")
        print("4. Total projects per department")
        print("5. Display both dashboard charts")
        print("0. Exit")
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            department_averages(df)
        elif choice == "2":
            show_top_performer(df)
        elif choice == "3":
            show_categories(df)
        elif choice == "4":
            projects_by_department(df)
        elif choice == "5":
            show_both_charts(df)
        elif choice == "0":
            print("Thank you for using Employee Performance Dashboard.")
            break
        else:
            print("Invalid choice. Please enter 0, 1, 2, 3, 4, or 5.")


if __name__ == "__main__":
    main()
