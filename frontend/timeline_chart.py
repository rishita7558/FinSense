import pandas as pd
import plotly.express as px

OBSIDIAN_BIOLUME_COLORS = {
    "Positive": "#00F0B5",
    "Optimistic": "#00F0B5",
    "Joy": "#00F0B5",
    "Neutral": "#E2B979",
    "Anxious": "#FFB703",
    "Negative": "#FF4D6D",
    "Fear": "#FF4D6D",
    "Anger": "#FF4D6D",
}


def create_timeline_chart(data):
    """Build an Obsidian Biolume & Champagne Gold Plotly chart for risk & sentiment over time."""
    df = pd.DataFrame(data)

    if df.empty:
        fig = px.scatter(title="No timeline data available.")
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(14,19,29,0.35)",
            font=dict(color="#94A3B8", family="Inter, sans-serif"),
        )
        return fig

    df["time"] = pd.to_datetime(df["time"])
    df = df.sort_values(by="time")

    fig = px.scatter(
        df,
        x="time",
        y="risk_score",
        color="emotion",
        color_discrete_map=OBSIDIAN_BIOLUME_COLORS,
        hover_data=["entities", "risk_level"],
        title="Quantitative Risk & Sentiment Trajectory",
        labels={"time": "Timestamp", "risk_score": "Risk Score", "emotion": "Sentiment"},
    )

    fig.update_traces(
        mode="lines+markers",
        line=dict(color="rgba(226, 185, 121, 0.32)", width=1.6),
        marker=dict(size=11, line=dict(width=1.5, color="#06080D")),
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(14, 19, 29, 0.35)",
        font=dict(color="#CBD5E1", family="Inter, sans-serif", size=12),
        title_font=dict(color="#F4F7FB", family="Space Grotesk, sans-serif", size=15),
        xaxis=dict(
            title="Time of Recording",
            gridcolor="rgba(255,255,255,0.07)",
            zerolinecolor="rgba(255,255,255,0.08)",
        ),
        yaxis=dict(
            title="Computed Financial Risk",
            gridcolor="rgba(255,255,255,0.07)",
            zerolinecolor="rgba(255,255,255,0.08)",
            range=[0, 105],
        ),
        legend=dict(
            bgcolor="rgba(6, 8, 13, 0.72)",
            bordercolor="rgba(255,255,255,0.07)",
            borderwidth=1,
        ),
        margin=dict(l=40, r=20, t=48, b=40),
    )

    return fig
