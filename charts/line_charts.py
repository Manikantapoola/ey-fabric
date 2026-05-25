import plotly.graph_objects as go
import colors
from charts.bar_charts import PBI_LAYOUT

def make_line_chart(df, x_col, y_col, title, color=colors.PBI_GOLD):
    """
    Creates an area-filled trend line chart matching Power BI aesthetics.
    """
    fig = go.Figure()
    
    # Format fill color as transparent version of the line color
    # Extract RGB from Hex if possible, or use standard alpha representation
    if color == colors.PBI_GOLD:
        fillcolor = "rgba(242, 200, 17, 0.08)"
    elif color == colors.PBI_BLUE:
        fillcolor = "rgba(17, 141, 255, 0.08)"
    else:
        fillcolor = "rgba(96, 94, 92, 0.08)"
        
    fig.add_trace(go.Scatter(
        x=df[x_col], 
        y=df[y_col],
        mode='lines+markers',
        line=dict(color=color, width=2),
        marker=dict(size=6, color=color),
        fill='tozeroy',
        fillcolor=fillcolor,
        text=[f"${v:,.2f}" for v in df[y_col]],
        hovertemplate="%{x}<br>Total: %{text}<extra></extra>"
    ))
    
    layout = PBI_LAYOUT.copy()
    layout['showlegend'] = False
    
    fig.update_layout(**layout, title=title, height=240)
    fig.update_yaxes(tickprefix="$", tickformat=",.0f")
    fig.update_yaxes(showgrid=True, gridcolor='#F3F2F1')
    
    return fig
