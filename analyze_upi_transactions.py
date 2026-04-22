from pathlib import Path
from html import escape
import pandas as pd


BASE_DIR = Path(__file__).parent
DATA_PATH = BASE_DIR / "upi_transactions_2024.csv"
OUT_DIR = BASE_DIR / "analysis_outputs"


def setup_output_folder():
    if not OUT_DIR.exists():
        OUT_DIR.mkdir(parents=True)


def get_data():
    df = pd.read_csv(DATA_PATH)

    
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df["month"] = df["timestamp"].dt.month
    df["month_label"] = df["timestamp"].dt.strftime("%b")

    df["success"] = df["transaction_status"] == "SUCCESS"
    df["failed"] = df["transaction_status"] == "FAILED"

    return df


def save_csv(df, name):
    df.to_csv(OUT_DIR / name, index=False)



def fmt_money(x):
    return f"{x:,.0f}"


def fmt_percent(x):
    return f"{x:.2f}%"



def start_svg(w, h, title):
    return [
        f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="{w/2}" y="30" text-anchor="middle" font-size="20" font-weight="bold">{escape(title)}</text>'
    ]


def axes(svg, left, top, w, h):
    bottom = top + h
    right = left + w

    svg.append(f'<line x1="{left}" y1="{bottom}" x2="{right}" y2="{bottom}" stroke="#333"/>')
    svg.append(f'<line x1="{left}" y1="{top}" x2="{left}" y2="{bottom}" stroke="#333"/>')


def finish_svg(path, content):
    content.append("</svg>")
    path.write_text("\n".join(content), encoding="utf-8")



def bar_chart(labels, values, title, ylabel, filename, color="#3498db", formatter=None):
    w, h = 1100, 650
    left, top = 80, 70
    right, bottom = 40, 130

    plot_w = w - left - right
    plot_h = h - top - bottom

    max_val = max(values) if values else 1

    svg = start_svg(w, h, title)
    axes(svg, left, top, plot_w, plot_h)

 
    for i in range(6):
        val = max_val * i / 5
        y = top + plot_h - (plot_h * i / 5)

        svg.append(f'<line x1="{left}" y1="{y}" x2="{left+plot_w}" y2="{y}" stroke="#eee"/>')
        svg.append(f'<text x="{left-8}" y="{y+4}" text-anchor="end" font-size="11">{fmt_money(val)}</text>')

    gap = 10
    bar_w = (plot_w - gap * (len(values)+1)) / max(len(values), 1)

    for i, (lab, val) in enumerate(zip(labels, values)):
        x = left + gap + i*(bar_w+gap)
        height = (val / max_val) * plot_h
        y = top + plot_h - height

        svg.append(f'<rect x="{x}" y="{y}" width="{bar_w}" height="{height}" fill="{color}" rx="3"/>')

        txt = formatter(val) if formatter else fmt_money(val)
        svg.append(f'<text x="{x+bar_w/2}" y="{y-5}" text-anchor="middle" font-size="10">{txt}</text>')

        svg.append(
            f'<text x="{x+bar_w/2}" y="{top+plot_h+20}" transform="rotate(-30 {x+bar_w/2} {top+plot_h+20})" font-size="11">{escape(str(lab))}</text>'
        )

    finish_svg(OUT_DIR / filename, svg)


def line_chart(labels, values, title, ylabel, filename, color="#e74c3c"):
    w, h = 1100, 650
    left, top = 80, 70
    right, bottom = 40, 120

    plot_w = w - left - right
    plot_h = h - top - bottom

    max_val = max(values) if values else 1
    min_val = min(values) if values else 0
    span = max(max_val - min_val, 1)

    svg = start_svg(w, h, title)
    axes(svg, left, top, plot_w, plot_h)

    points = []

    for i, v in enumerate(values):
        x = left + plot_w * i / max(len(values)-1, 1)
        y = top + plot_h - ((v - min_val) / span * plot_h)
        points.append((x, y, v))

        svg.append(f'<text x="{x}" y="{top+plot_h+25}" text-anchor="middle" font-size="11">{labels[i]}</text>')

    if points:
        poly = " ".join(f"{x},{y}" for x, y, _ in points)
        svg.append(f'<polyline points="{poly}" fill="none" stroke="{color}" stroke-width="2"/>')

        for x, y, v in points:
            svg.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{color}"/>')
            svg.append(f'<text x="{x}" y="{y-8}" text-anchor="middle" font-size="10">{fmt_money(v)}</text>')

    finish_svg(OUT_DIR / filename, svg)



def monthly_analysis(df):
    summary = (
        df.groupby(["month", "month_label"])
        .agg(
            count=("transaction id", "count"),
            total=("amount (INR)", "sum")
        )
        .reset_index()
        .sort_values("month")
    )

    save_csv(summary, "monthly_summary.csv")

    line_chart(summary["month_label"], summary["count"],
               "Monthly Transactions", "Count", "monthly_txn.svg")

    line_chart(summary["month_label"], summary["total"],
               "Monthly Amount", "Amount", "monthly_amount.svg")


def transaction_types(df):
    summary = df["transaction type"].value_counts().reset_index()
    summary.columns = ["type", "count"]

    save_csv(summary, "txn_type.csv")

    bar_chart(summary["type"], summary["count"],
              "Transaction Types", "Count", "txn_types.svg")



def main():
    setup_output_folder()
    df = get_data()

    transaction_types(df)
    monthly_analysis(df)

    print("Done. Check output folder.")


if __name__ == "__main__":
    main()