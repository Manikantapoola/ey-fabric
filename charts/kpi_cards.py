def pbi_kpi_card(title, value, delta=None, delta_positive=True, delta_label="vs last month"):
    """
    Renders a standard Power BI KPI card as HTML with high legibility.
    """
    delta_color = "#107C10" if delta_positive else "#A80000"
    delta_arrow = "▲" if delta_positive else "▼"
    delta_html = f'<div style="font-size:12px;color:{delta_color};margin-top:4px;font-weight:600;">{delta_arrow} {delta} {delta_label}</div>' if delta else ""
    return f"""
    <div style="background:#FFFFFF;border-radius:4px;padding:16px 18px;
                border:0.5px solid #C8C6C4;height:100%;box-shadow: 0 1px 3px rgba(0,0,0,0.02);">
        <div style="font-size:12px;color:#4B4B4B;text-transform:uppercase;
                    letter-spacing:0.06em;margin-bottom:6px;font-weight:700;">{title}</div>
        <div style="font-size:32px;font-weight:700;color:#111111;line-height:1.1;">{value}</div>
        {delta_html}
    </div>
    """

def pbi_severity_card(severity, count, color):
    """
    Renders an Anomaly Report severity KPI card with a left-bordered brand color.
    """
    return f"""
    <div style="background:#FFFFFF;border-radius:4px;padding:16px 18px;
                border:0.5px solid #C8C6C4;border-left:5px solid {color} !important;
                height:100%;box-shadow: 0 1px 3px rgba(0,0,0,0.02);">
        <div style="font-size:12px;color:#4B4B4B;text-transform:uppercase;
                    letter-spacing:0.06em;margin-bottom:6px;font-weight:700;">{severity} Anomalies</div>
        <div style="font-size:34px;font-weight:700;color:#111111;line-height:1.1;">{count}</div>
    </div>
    """

def pbi_ai_bar(insight_text):
    """
    Renders the Power BI bottom AI insight bar.
    """
    return f"""
    <div style="background:#EF6950;border-radius:4px;padding:14px 18px;
                display:flex;align-items:flex-start;gap:12px;margin-top:12px;
                border: 0.5px solid #D05030;box-shadow: 0 2px 4px rgba(239,105,80,0.15);">
        <div style="background:rgba(255,255,255,0.22);border-radius:2px;
                    padding:2px 10px;font-size:11px;color:#fff;
                    font-weight:700;flex-shrink:0;margin-top:1px;text-transform:uppercase;letter-spacing:0.05em;">AI Insight</div>
        <div style="font-size:13.5px;color:#FFFFFF;line-height:1.5;font-weight:600;">{insight_text}</div>
    </div>
    """
