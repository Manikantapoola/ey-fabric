import plotly.graph_objects as go
import colors
from charts.bar_charts import PBI_LAYOUT, BAR_COLORS

def make_donut_chart(labels, values, title):
    """
    Creates a high-fidelity Power BI donut chart with center annotation.
    Groups minor categories into "Other Accounts" to prevent label clutter.
    """
    # Combine and sort descending by value
    paired = sorted(zip(labels, values), key=lambda x: x[1], reverse=True)
    
    # Group categories beyond top 5 into "Other Accounts"
    if len(paired) > 5:
        top_n = paired[:4]
        other_val = sum(x[1] for x in paired[4:])
        if other_val > 0:
            top_n.append(("Other Accounts", other_val))
        labels_clean = [x[0] for x in top_n]
        values_clean = [x[1] for x in top_n]
    else:
        labels_clean = [x[0] for x in paired]
        values_clean = [x[1] for x in paired]
        
    total_val = sum(values)
    
    # Assign specific colors, ensuring "Other Accounts" is neutral grey
    color_map = []
    for i, label in enumerate(labels_clean):
        if label == "Other Accounts":
            color_map.append("#A19F9D") # Neutral grey
        else:
            color_map.append(BAR_COLORS[i % len(BAR_COLORS)])
            
    fig = go.Figure(go.Pie(
        labels=labels_clean, 
        values=values_clean,
        hole=0.68,
        marker=dict(colors=color_map, line=dict(color='#FFFFFF', width=2)),
        textinfo='none', # Hide default text labels to prevent overlapping
        hoverinfo='label+value+percent',
        hovertemplate="<b>%{label}</b><br>Txns: %{value:,}<br>Share: %{percent}<extra></extra>",
        direction='clockwise',
        sort=False,
        domain=dict(x=[0, 0.65]) # Shift donut to the left
    ))
    
    layout = PBI_LAYOUT.copy()
    layout['showlegend'] = True
    
    # Vertical legend on the right
    layout['legend'] = dict(
        orientation="v",
        yanchor="middle",
        y=0.5,
        xanchor="left",
        x=0.70,
        font=dict(size=10, color="#252423") # Darker and larger font for absolute legibility
    )
    
    # Set center annotation (aligned with the shifted donut at x=0.325)
    layout['annotations'] = [dict(
        text=f"<span style='font-size:18px;font-weight:bold;color:#252423;'>{total_val:,}</span><br><span style='font-size:10px;color:#605E5C;text-transform:uppercase;font-weight:600;'>Total Txns</span>",
        x=0.325, 
        y=0.5, 
        showarrow=False,
        align='center'
    )]
    
    fig.update_layout(**layout, title=title, height=280)
    
    return fig
