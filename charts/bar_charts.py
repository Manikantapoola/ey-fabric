import plotly.graph_objects as go
import pandas as pd
import colors

# Shared layout for all charts
PBI_LAYOUT = dict(
    font=dict(family="Segoe UI, Arial, sans-serif", size=11, color="#252423"),
    paper_bgcolor="#FFFFFF",
    plot_bgcolor="#FFFFFF",
    margin=dict(l=8, r=8, t=32, b=8),
    title_font=dict(size=13, color="#252423", family="Segoe UI", weight="bold"),
    xaxis=dict(
        gridcolor="#F3F2F1", 
        linecolor="#E0DFDE",
        tickfont=dict(size=11, color="#252423"), # High contrast dark text
        title_font=dict(size=11, color="#252423")
    ),
    yaxis=dict(
        gridcolor="#F3F2F1", 
        linecolor="#E0DFDE",
        tickfont=dict(size=11, color="#252423"), # High contrast dark text
        title_font=dict(size=11, color="#252423")
    ),
    showlegend=True,
    legend=dict(
        font=dict(size=10, color="#252423"),
        bgcolor="rgba(0,0,0,0)",
        bordercolor="rgba(0,0,0,0)"
    ),
    hoverlabel=dict(
        bgcolor="#252423", 
        font_color="#FFFFFF",
        font_size=11, font_family="Segoe UI"
    ),
)

BAR_COLORS = [
    colors.PBI_GOLD, 
    colors.PBI_BLUE, 
    colors.PBI_ORANGE, 
    colors.PBI_DARK_BLUE, 
    colors.PBI_GREEN, 
    colors.PBI_RED
]

def make_hbar_chart(df, x_col, y_col, title):
    """
    Creates a high-fidelity Power BI styled horizontal bar chart.
    """
    # Ensure data is sorted descending
    df_sorted = df.sort_values(by=x_col, ascending=True) # Ascending true so that in orientation='h', highest values show at the top of the chart
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df_sorted[x_col],
        y=df_sorted[y_col],
        orientation='h',
        marker_color=BAR_COLORS[:len(df_sorted)],
        text=[f"${v:,.0f}" if v >= 1000 else f"${v:,.2f}" for v in df_sorted[x_col]],
        textposition='outside',
        textfont=dict(size=10, color="#252423", weight="bold"), # Bold for readability
        cliponaxis=False
    ))
    
    layout = PBI_LAYOUT.copy()
    layout['showlegend'] = False
    layout['margin'] = dict(l=120, r=60, t=35, b=25) # Generous margins to prevent text clipping
    
    fig.update_layout(**layout, title=title, height=280)
    fig.update_xaxes(tickprefix="$", tickformat=",.0f")
    fig.update_yaxes(showline=True, linewidth=1, linecolor='#E0DFDE')
    fig.update_xaxes(showline=False, showgrid=True, gridcolor='#F3F2F1')
    
    return fig

def make_stacked_anomaly_chart(flagged_df, title="Anomalies by Type"):
    """
    Creates a stacked bar chart showing anomalies by type and colored by severity.
    """
    # Count severity occurrence per anomaly type
    # Target anomaly types to always show, even if count is 0
    all_types = ['Round Number', 'Duplicate ID', 'Missing Desc', 'Statistical Outlier', 'Off-Hours', 'Imbalance']
    severities = ['Critical', 'High', 'Medium', 'Low']
    
    severity_colors = {
        'Critical': colors.PBI_RED,
        'High': colors.PBI_ORANGE,
        'Medium': colors.PBI_GOLD,
        'Low': colors.PBI_GREEN
    }
    
    # Initialize empty counts
    counts_dict = {sev: {t: 0 for t in all_types} for sev in severities}
    
    if not flagged_df.empty:
        # Group by flag_type and severity to get counts
        grouped = flagged_df.groupby(['flag_type', 'severity']).size().reset_index(name='count')
        for _, row in grouped.iterrows():
            f_type = row['flag_type']
            sev = row['severity']
            count = row['count']
            if f_type in counts_dict.get(sev, {}):
                counts_dict[sev][f_type] = count
                
    fig = go.Figure()
    
    for sev in severities:
        y_values = [counts_dict[sev][t] for t in all_types]
        fig.add_trace(go.Bar(
            name=sev,
            x=all_types,
            y=y_values,
            marker_color=severity_colors[sev],
            text=[str(v) if v > 0 else "" for v in y_values],
            textposition='inside',
            textfont=dict(size=10, color="#FFFFFF" if sev in ['Critical', 'High'] else "#252423")
        ))
        
    layout = PBI_LAYOUT.copy()
    layout['barmode'] = 'stack'
    layout['showlegend'] = True
    layout['legend'] = dict(
        orientation="h",
        yanchor="bottom",
        y=1.02,
        xanchor="right",
        x=1,
        font=dict(size=10, color="#605E5C")
    )
    
    fig.update_layout(**layout, title=title, height=280)
    fig.update_yaxes(showgrid=True, gridcolor='#F3F2F1')
    
    return fig
