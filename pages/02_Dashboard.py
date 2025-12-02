import streamlit as st
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle
import pandas as pd
import threading
import json
import os

_lock = threading.Lock()

# Constants for colors and fonts
TEAL_START = "#2E8CA8"
TEAL_END = "#1F6C86"
TEAL = "#2E8CA8"
LIGHT_TEAL = "#BFE2EA"
GRID_LINE_COLOR = "#D9D9D9"
FONT_FAMILY = "Segoe UI, Calibri, sans-serif"
PRIMARY_COLOR = "#0066cc"
SECONDARY_COLOR = "#00a8e8"
ACCENT_COLOR = "#00d9ff"
SUCCESS_COLOR = "#00b894"
WARNING_COLOR = "#fdcb6e"

st.set_page_config(
    page_title="Dashboard - Analytics",
    layout="wide",
)

# Add page transition and animation styles
st.markdown("""
<style>
    /* Page transition and animation */
    @keyframes fadeIn {
        from {
            opacity: 0;
            transform: translateY(10px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes slideInLeft {
        from {
            opacity: 0;
            transform: translateX(-20px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    @keyframes slideInRight {
        from {
            opacity: 0;
            transform: translateX(20px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    @keyframes scaleIn {
        from {
            opacity: 0;
            transform: scale(0.95);
        }
        to {
            opacity: 1;
            transform: scale(1);
        }
    }
    
    /* Apply animations to main containers */
    .main {
        animation: fadeIn 0.6s ease-out;
    }
    
    [data-testid="stMarkdownContainer"] {
        animation: fadeIn 0.5s ease-out;
    }
    
    [data-testid="stMetricValue"] {
        animation: scaleIn 0.5s ease-out;
    }
    
    /* Smooth transitions for interactive elements */
    * {
        transition: all 0.3s ease;
    }
    
    button {
        transition: all 0.3s ease !important;
    }
</style>
""", unsafe_allow_html=True)

# Check if data is processed
if 'processed' not in st.session_state or not st.session_state.processed:
    st.markdown("""
    <div style="
        background: linear-gradient(135deg, #ffebee 0%, #ffcdd2 100%);
        padding: 20px;
        border-radius: 8px;
        border-left: 4px solid #d32f2f;
        animation: slideInLeft 0.5s ease-out;
    ">
        <h3 style="color: #c62828; margin-top: 0;">⚠️ No Data Processed Yet</h3>
        <p>Please go to <b>Home page</b>, upload an Excel file, and click <b>Process & Go to Dashboard</b></p>
    </div>
    """, unsafe_allow_html=True)
    st.info("Navigate using the sidebar: Home → Upload Excel → Click 'Process & Go to Dashboard'")
    st.stop()

# Check if we have results or summary data
if ('results_df' not in st.session_state or st.session_state.results_df is None) and \
   ('summary_data' not in st.session_state or st.session_state.summary_data is None):
    st.error("❌ No results data found. Please process a file first.")
    st.stop()

# Helper functions

def gradient_header(title):
    """Render a header bar with gradient teal background and white centered title text."""
    header_style = f'''
    <style>
        .header-bar {{
            background: linear-gradient(90deg, {TEAL_START}, {TEAL_END});
            color: white;
            font-weight: bold;
            font-size: 14pt;
            height: 28px;
            line-height: 28px;
            text-align: center;
            font-family: {FONT_FAMILY};
            margin-bottom: 16px;
            border-radius: 4px;
            box-shadow: 0 2px 6px rgba(0, 102, 204, 0.15);
            animation: slideInLeft 0.5s ease-out;
        }}
    </style>
    '''
    st.markdown(header_style, unsafe_allow_html=True)
    st.markdown(f'<div class="header-bar">{title}</div>', unsafe_allow_html=True)

def donut_chart(label, value, alt_text):
    """Create a donut chart with the specified parameters and render it in Streamlit."""
    remainder = 100 - value
    sizes = [value, remainder]
    colors = [TEAL, LIGHT_TEAL]

    fig, ax = plt.subplots(figsize=(2, 2), dpi=80, subplot_kw=dict(aspect="equal"))
    wedges, _ = ax.pie(sizes,
                       colors=colors,
                       startangle=90,
                       wedgeprops=dict(width=0.3, edgecolor='white'))

    centre_circle = Circle((0, 0), 0.70, fc='white')
    ax.add_artist(centre_circle)

    ax.text(
        0, 0, f"{value}%",
        ha='center',
        va='center',
        fontsize=12,
        fontweight='bold',
        fontfamily='Segoe UI'
    )

    plt.text(
        0, -1.2, label,
        ha='center',
        va='center',
        fontsize=10,
        fontfamily='Segoe UI'
    )

    ax.axis('equal')
    plt.tight_layout()

    st.pyplot(fig)
    plt.close(fig)

def render_donut_section(donut_data=None):
    """Render donut charts section with calculated utilization data."""
    gradient_header("Optimization Dashboard")
    
    try:
        from utilization_graphs import calculate_utilization_graph, get_graph_data_for_display
        
        if 'merged_df' in st.session_state and st.session_state.merged_df is not None:
            merged_df = st.session_state.merged_df
            
            # Calculate utilization graph data
            graph_data = calculate_utilization_graph(merged_df)
            display_data = get_graph_data_for_display(graph_data)
            
            # Extract percentages for donut charts from the display_data
            # display_data has: labels, percentages, values lists and categories dict
            donut_data = [
                ("Elimination", int(round(display_data['categories']['Elimination']['percentage'])), "Elimination donut"),
                ("Automation Standard", int(round(display_data['categories']['Automation Standard']['percentage'])), "Automation Standard donut"),
                ("Automation Agentic AI", int(round(display_data['categories']['Automation Agentic AI']['percentage'])), "Automation Agentic AI donut"),
            ]
        else:
            # Fallback to default data if no merged_df
            donut_data = [
                ("Elimination", 33, "Elimination donut 33%"),
                ("Automation Standard", 33, "Automation Standard donut 33%"),
                ("Automation Agentic AI", 34, "Automation Agentic AI donut 34%"),
            ]
    except ImportError:
        st.error("utilization_graphs module not found.")
        donut_data = [
            ("Elimination", 33, "Elimination donut 33%"),
            ("Automation Standard", 33, "Automation Standard donut 33%"),
            ("Automation Agentic AI", 34, "Automation Agentic AI donut 34%"),
        ]
    except Exception as e:
        st.error(f"Error calculating utilization graphs: {e}")
        donut_data = [
            ("Elimination", 33, "Elimination donut 33%"),
            ("Automation Standard", 33, "Automation Standard donut 33%"),
            ("Automation Agentic AI", 34, "Automation Agentic AI donut 34%"),
        ]
    
    cols = st.columns(3, gap="medium")
    for col, (label, value, alttext) in zip(cols, donut_data):
        with col:
            donut_chart(label, value, alttext)

def styled_table(df, col_widths, remark_align='left', row_heights=None):
    """Render a styled table with specific column widths, colors, and spacing."""
    styled = df.style.set_table_styles([
        {'selector': 'th', 'props': [
            ('background', f'linear-gradient(90deg, {TEAL_START}, {TEAL_END})'),
            ('color', 'white'),
            ('font-weight', 'bold'),
            ('font-family', FONT_FAMILY),
            ('text-align', 'center'),
            ('padding', '8px 12px'),
            ('border', f'1px solid {GRID_LINE_COLOR}'),
            ('height', '24px')
        ]},
        {'selector': 'td', 'props': [
            ('padding', '8px 12px'),
            ('border', f'1px solid {GRID_LINE_COLOR}'),
            ('font-family', FONT_FAMILY),
            ('font-size', '10pt')
        ]}
    ])

    if 'Remarks/information icon' in df.columns:
        styled = styled.set_properties(subset=['Remarks/information icon'], **{'text-align': remark_align})

    return styled

def render_overall_rl_section(data=None):
    """Render Overall RL section with calculated values from RL module."""
    gradient_header("Overall RL")
    
    try:
        from rl_calculations import calculate_rl_tables
        
        if 'merged_df' in st.session_state and st.session_state.merged_df is not None:
            merged_df = st.session_state.merged_df
            overall_rl, gradewise_df, metrics = calculate_rl_tables(merged_df)
            
            data = {
                "Period": ["H1Y1", "H2Y1", "H1Y2"],
                "RL": [f"{overall_rl['H1Y1']:.2f}", f"{overall_rl['H2Y1']:.2f}", f"{overall_rl['H1Y2']:.2f}"],
                "Remarks/Information": [
                    "140 Tickets productivity No automation",
                    "160 Tickets productivity 50% automation",
                    "160 Tickets productivity, 100% Automation + Left Shift"
                ]
            }
            
            df = pd.DataFrame(data)
            styled = df.style.set_table_styles([{
                'selector': 'th',
                'props': [
                    ('background', f'linear-gradient(90deg, {TEAL_START}, {TEAL_END})'),
                    ('color', 'white'),
                    ('font-weight', 'bold'),
                    ('font-family', FONT_FAMILY),
                    ('text-align', 'center'),
                    ('padding', '8px 12px'),
                    ('border', f'1px solid {GRID_LINE_COLOR}'),
                    ('height', '24px')
                ]
            }]).set_properties(**{
                'padding': '8px 12px',
                'font-family': FONT_FAMILY,
                'font-size': '10pt',
                'border': f'1px solid {GRID_LINE_COLOR}'
            })
            st.dataframe(styled.hide(axis='index'), use_container_width=True, hide_index=True)

            # Conditional visible note below the Overall RL table (high visibility)
            total_pct = st.session_state.get('total_non_ticketed_percent', None)
            if st.session_state.get('has_non_ticketed'):
                if total_pct is not None and isinstance(total_pct, (int, float)):
                    if total_pct <= 10:
                        note = "5%-10% of non-ticketed activities are considered in the RL."
                    else:
                        note = "The % of non-ticketed activities is >10%, kindly consider updating the RL accordingly for the additional non-ticketed activities."

                    st.markdown(f"""
                    <div style="background:#fff4e5; border-left:6px solid #ff8800; padding:14px; border-radius:6px; font-weight:800; color:#4b2c00; margin-top:12px;">
                        {note}
                    </div>
                    """, unsafe_allow_html=True)
        else:
            st.warning("No merged data available. Please process a file first.")
    except ImportError:
        st.error("rl_calculations module not found.")
    except Exception as e:
        st.error(f"Error calculating Overall RL: {e}")

def render_optimization_summary_section(data=None):
    """Render Optimization Summary with option to use custom data."""
    gradient_header("Optimization Summary")
    
    if data is None:
        # Try to load from session state first
        if 'summary_data' in st.session_state and st.session_state.summary_data:
            summary_data = st.session_state.summary_data
        # Otherwise try to load from summary_output.json
        elif os.path.exists("summary_output.json"):
            try:
                with open("summary_output.json", "r") as f:
                    summary_data = json.load(f)
            except Exception as e:
                st.error(f"Error loading summary data: {e}")
                summary_data = None
        else:
            summary_data = None
        
        if summary_data:
            data = {
                "Lever": [
                    "Elimination",
                    "Automation",
                    "Automation-Agentic AI",
                    "Left Shift"
                ],
                "# of Usecases": [
                    summary_data.get("elimination_array", [0, 0, 0])[0],
                    summary_data.get("automation_array", [0, 0, 0])[0],
                    summary_data.get("automation_agent_array", [0, 0, 0])[0],
                    summary_data.get("left_shift_array", [0, 0, 0])[0]
                ],
                "Ticket Volume": [
                    f"{summary_data.get('elimination_array', [0, 0, 0])[1]:.2f}",
                    f"{summary_data.get('automation_array', [0, 0, 0])[1]:.2f}",
                    f"{summary_data.get('automation_agent_array', [0, 0, 0])[1]:.2f}",
                    f"{summary_data.get('left_shift_array', [0, 0, 0])[1]:.2f}"
                ],
                "FTE": [
                    f"{summary_data.get('elimination_array', [0, 0, 0])[2]:.2f}",
                    f"{summary_data.get('automation_array', [0, 0, 0])[2]:.2f}",
                    f"{summary_data.get('automation_agent_array', [0, 0, 0])[2]:.2f}",
                    f"{summary_data.get('left_shift_array', [0, 0, 0])[2]:.2f}"
                ]
            }
        else:
            data = {
                "Lever": [
                    "Elimination",
                    "Automation",
                    "Automation-Agentic AI",
                    "Left Shift"
                ],
                "# of Usecases": ["", "", "", ""],
                "Ticket Volume": ["", "", "", ""],
                "FTE": ["", "", "", ""]
            }
    
    df = pd.DataFrame(data)
    st.dataframe(df.style.set_table_styles([{
        'selector': 'th',
        'props': [
            ('background', f'linear-gradient(90deg, {TEAL_START}, {TEAL_END})'),
            ('color', 'white'),
            ('font-weight', 'bold'),
            ('font-family', FONT_FAMILY),
            ('text-align', 'center'),
            ('padding', '8px 12px'),
            ('border', f'1px solid {GRID_LINE_COLOR}'),
            ('height', '24px')
        ]
    }]).set_properties(subset=['Lever'], **{'font-weight':'bold', 'padding': '8px 12px', 'font-family': FONT_FAMILY, 'font-size':'10pt'}).hide(axis='index'),
    use_container_width=True, hide_index=True)

def render_other_tools_section(data=None):
    """Render Other Recommended Tools with calculated values and conditional tool recommendations."""
    gradient_header("Other Recommended Tools")
    
    try:
        from other_recommended_tools import calculate_other_recommended_tools
        
        # Get the merged DataFrame from session state
        if 'merged_df' in st.session_state and st.session_state.merged_df is not None:
            merged_df = st.session_state.merged_df
            tools_df, raw_data = calculate_other_recommended_tools(merged_df)
            
            # Build a 2-column display: Column 1 = Conditions/Values, Column 2 = Tools (if condition met)
            tools_mapping = {
                "P1/P2": "CRTSIT Assist",
                "FLR": "SOP Genius Recommended",
                "Triaging Effort": "Auto Ticket Triaging"
            }
            
            criteria_values = []
            tool_recommendations = []
            
            # P1/P2
            p1_p2_display = f"P1/P2: {raw_data['p1_p2']:.2f}"
            criteria_values.append(p1_p2_display)
            tool_recommendations.append(tools_mapping["P1/P2"] if raw_data["conditions_met"]["p1_p2_show"] else "")
            
            # FLR
            flr_display = f"FLR: {raw_data['flr_percentage']:.2f}%"
            criteria_values.append(flr_display)
            tool_recommendations.append(tools_mapping["FLR"] if raw_data["conditions_met"]["flr_show"] else "")
            
            # Triaging Effort
            triaging_display = f"Triaging Effort: {raw_data['triaging_effort']:.2f}"
            criteria_values.append(triaging_display)
            tool_recommendations.append(tools_mapping["Triaging Effort"] if raw_data["conditions_met"]["triaging_effort_show"] else "")
            
            # Service Improvement (always shown)
            criteria_values.append("Service Improvement Recommendation")
            tool_recommendations.append("Ticket Quality Audit Tool")
            
            # Add additional static row
            criteria_values.append("")
            tool_recommendations.append("ServiceNow Performance Analytics")
            
            # Create display DataFrame
            display_data = {
                "Metrics": criteria_values,
                "Tool/Action": tool_recommendations
            }
            
            df_display = pd.DataFrame(display_data)
            
            # Apply styling
            styled = df_display.style.set_table_styles([{
                'selector': 'th',
                'props': [
                    ('background', f'linear-gradient(90deg, {TEAL_START}, {TEAL_END})'),
                    ('color', 'white'),
                    ('font-weight', 'bold'),
                    ('font-family', FONT_FAMILY),
                    ('text-align', 'center'),
                    ('padding', '8px 12px'),
                    ('border', f'1px solid {GRID_LINE_COLOR}'),
                    ('height', '24px')
                ]
            }]).set_properties(**{
                'padding': '8px 12px',
                'font-family': FONT_FAMILY,
                'font-size': '10pt',
                'border': f'1px solid {GRID_LINE_COLOR}'
            })
            
            st.dataframe(styled.hide(axis='index'), use_container_width=True, hide_index=True)
            
            # Show condition thresholds in expander
            with st.expander("ℹ️ Condition Thresholds"):
                col1, col2 = st.columns(2)
                with col1:
                    st.write("**Metric Thresholds:**")
                    st.markdown("""
                    - **P1/P2**: >= 10
                    - **FLR**: < 30%
                    - **Triaging Effort**: > 1 FTE
                    """)
                with col2:
                    st.write("**Current Status:**")
                    status_text = f"""
                    - P1/P2: {raw_data['p1_p2']} {'✓ meets threshold' if raw_data['conditions_met']['p1_p2_show'] else '✗ below threshold'}
                    - FLR: {raw_data['flr_percentage']}% {'✓ meets threshold' if raw_data['conditions_met']['flr_show'] else '✗ above threshold'}
                    - Triaging: {raw_data['triaging_effort']} {'✓ meets threshold' if raw_data['conditions_met']['triaging_effort_show'] else '✗ below threshold'}
                    """
                    st.markdown(status_text)
        else:
            st.warning("No merged data available. Please process a file first.")
            
    except ImportError:
        st.error("calculate_other_recommended_tools module not found. Please ensure other_recommended_tools.py exists.")
    except Exception as e:
        st.error(f"Error rendering Other Recommended Tools: {e}")

def render_gradewise_mnm_rl_section(data=None):
    """Render GradeWise MnM RL section with calculated values from RL module."""
    gradient_header("GradeWise MnM RL")
    
    try:
        from rl_calculations import calculate_rl_tables
        
        if 'merged_df' in st.session_state and st.session_state.merged_df is not None:
            merged_df = st.session_state.merged_df
            overall_rl, gradewise_df, metrics = calculate_rl_tables(merged_df)
            
            # Rename Grade column for display
            display_df = gradewise_df.copy()
            
            # Format all numeric columns to 2 decimal places
            numeric_cols = display_df.select_dtypes(include=['float64', 'float32']).columns
            for col in numeric_cols:
                display_df[col] = display_df[col].apply(lambda x: f"{x:.2f}" if isinstance(x, (int, float)) else x)
            

            header_style = [{
                'selector': 'th',
                'props': [
                    ('background', f'linear-gradient(90deg, {TEAL_START}, {TEAL_END})'),
                    ('color', 'white'),
                    ('font-weight', 'bold'),
                    ('font-family', FONT_FAMILY),
                    ('text-align', 'center'),
                    ('padding', '8px 12px'),
                    ('border', f'1px solid {GRID_LINE_COLOR}'),
                    ('height', '24px'),
                    ('min-width', '50px')
                ]
            }]

            styled = display_df.style.set_table_styles(header_style + [
                {'selector': 'td', 'props': [
                    ('border', f'1px solid {GRID_LINE_COLOR}'),
                    ('height', '24px'),
                    ('padding', '8px 12px'),
                    ('font-family', FONT_FAMILY),
                    ('font-size', '9pt')
                ]}
            ], overwrite=False)
            
            st.dataframe(styled.hide(axis='index'), use_container_width=True, hide_index=True)
        else:
            st.warning("No merged data available. Please process a file first.")
    except ImportError:
        st.error("rl_calculations module not found.")
    except Exception as e:
        st.error(f"Error calculating GradeWise MnM RL: {e}")

def render_non_ticketed_summary_section():
    """Render Non-Ticketed Activities Summary section if data is available."""
    # Check if non-ticketed data exists and has been submitted
    if ('has_non_ticketed' not in st.session_state or 
        not st.session_state.has_non_ticketed or 
        not st.session_state.selected_activities or
        not any(data.get('checked', False) for data in st.session_state.selected_activities.values())):
        return  # Don't render if no non-ticketed data
    
    gradient_header("Non-Ticketed Activities Summary")
    
    # Collect selected activities
    activities_list = []
    total_pct = 0
    
    for activity_name, activity_data in st.session_state.selected_activities.items():
        if activity_data.get('checked', False):
            percentage = activity_data.get('percentage', 0)
            
            # Get feasibility from fixed mapping
            feasibility_mapping = {
                "Monitoring": "Automation Feasible",
                "Health Check": "Elimination",
                "Reporting": "Automation Feasible",
                "Coordination": "Not Feasible",
                "MIM / Defect mgmt / Release Mgmt Calls": "Partial Automation",
                "Others": "Not Feasible"
            }
            
            feasibility = feasibility_mapping.get(activity_name, "Not Feasible")
            
            activities_list.append({
                "Activity Type": activity_name,
                "% Allocation": f"{percentage}%",
                "Automation Feasibility": feasibility
            })
            
            total_pct += percentage
    
    if activities_list:
        # Create DataFrame
        df = pd.DataFrame(activities_list)
        
        # Add total row
        total_row = {
            "Activity Type": "Total",
            "% Allocation": f"{total_pct}%",
            "Automation Feasibility": ""
        }
        
        # Display table
        styled = df.style.set_table_styles([{
            'selector': 'th',
            'props': [
                ('background', f'linear-gradient(90deg, {TEAL_START}, {TEAL_END})'),
                ('color', 'white'),
                ('font-weight', 'bold'),
                ('font-family', FONT_FAMILY),
                ('text-align', 'center'),
                ('padding', '8px 12px'),
                ('border', f'1px solid {GRID_LINE_COLOR}'),
                ('height', '24px')
            ]
        }, {
            'selector': 'td',
            'props': [
                ('padding', '8px 12px'),
                ('border', f'1px solid {GRID_LINE_COLOR}'),
                ('font-family', FONT_FAMILY),
                ('font-size', '10pt')
            ]
        }])
        
        st.dataframe(styled.hide(axis='index'), use_container_width=True)
        
        # Display total with warning if applicable
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            st.write(f"**Total: {total_pct}%**")
        
        with col2:
            if st.session_state.show_warning and total_pct > 20:
                st.warning(f"⚠️ {total_pct}% exceeds 20%")
            else:
                st.success(f"✓ {total_pct}% within acceptable range")
        
        # Display range info
        if 'selected_range' in st.session_state and st.session_state.selected_range:
            st.info(f"📊 Range Selected: {st.session_state.selected_range}")

def main():
    # Apply global CSS with professional styling and animations
    st.markdown(f"""
    <style>
        /* Dashboard container styling */
        .block-container {{
            padding: 0.5in 0.5in 0.5in 0.5in;
            background-color: #f8f9fa;
            font-family: 'Segoe UI', Calibri, sans-serif;
            font-size: 10pt;
            color: #333;
        }}

        .section-spacing {{
            margin-top: 20px;
            margin-bottom: 20px;
            animation: fadeIn 0.6s ease-out;
        }}

        .header-bar {{
            height: 28px;
            line-height: 28px;
            font-weight: 700;
            font-size: 14pt;
            color: white;
            text-align: center;
            font-family: 'Segoe UI', Calibri, sans-serif;
            border-radius: 4px;
            margin-bottom: 16px;
            box-shadow: 0 2px 4px rgba(0, 102, 204, 0.15);
            animation: slideInLeft 0.5s ease-out;
        }}

        /* Dashboard title styling */
        .dashboard-title {{
            background: linear-gradient(135deg, #0066cc 0%, #00a8e8 100%);
            padding: 30px;
            border-radius: 8px;
            color: white;
            text-align: center;
            animation: fadeIn 0.6s ease-out;
            box-shadow: 0 4px 12px rgba(0, 102, 204, 0.2);
            margin-bottom: 20px;
        }}
        
        .dashboard-title h1 {{
            margin: 0;
            font-size: 36px;
            font-weight: 900;
            letter-spacing: -0.5px;
        }}
        
        .dashboard-title p {{
            margin: 8px 0 0 0;
            font-size: 14px;
            opacity: 0.95;
            letter-spacing: 0.5px;
        }}

        .stDataFrame, .stTable {{
            max-width: 100%;
            animation: fadeIn 0.5s ease-out;
        }}
        
        /* Section wrapper */
        .section-wrapper {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 20px;
            border-left: 4px solid #0066cc;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
            animation: slideInRight 0.5s ease-out;
        }}
        
        /* Professional card styling */
        .metric-card {{
            background: linear-gradient(135deg, rgba(0, 102, 204, 0.05) 0%, rgba(0, 168, 232, 0.05) 100%);
            padding: 16px;
            border-radius: 6px;
            border: 1px solid #e0e7ff;
            margin-bottom: 12px;
            transition: all 0.3s ease;
        }}
        
        .metric-card:hover {{
            border-color: #0066cc;
            box-shadow: 0 2px 8px rgba(0, 102, 204, 0.12);
            transform: translateY(-2px);
        }}
        
        /* Button styling */
        .stButton > button {{
            background: linear-gradient(135deg, #0066cc 0%, #004499 100%);
            color: white;
            border: none;
            border-radius: 6px;
            padding: 10px 20px;
            font-weight: 600;
            transition: all 0.3s ease;
            box-shadow: 0 2px 4px rgba(0, 102, 204, 0.2);
        }}
        
        .stButton > button:hover {{
            transform: translateY(-2px);
            box-shadow: 0 4px 8px rgba(0, 102, 204, 0.3);
        }}
        
        /* Info/Warning/Success boxes styling */
        .stAlert {{
            animation: slideInLeft 0.4s ease-out;
            border-radius: 6px;
        }}
        
        /* Divider styling */
        hr {{
            border: none;
            height: 2px;
            background: linear-gradient(90deg, rgba(0, 102, 204, 0) 0%, rgba(0, 102, 204, 0.3) 50%, rgba(0, 102, 204, 0) 100%);
            margin: 25px 0;
        }}
        
        /* Column layout styling */
        .stColumns {{
            animation: fadeIn 0.6s ease-out;
        }}
    </style>
    """, unsafe_allow_html=True)

    # Professional Dashboard Header with animation
    st.markdown("""
    <div class="dashboard-title">
        <h1>📊 Dashboard Analytics</h1>
        <p>Real-time Resource Estimation & Automation Analytics</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown('<div class="section-spacing"></div>', unsafe_allow_html=True)
    
    # Header with file info and controls
    col1, col2, col3 = st.columns([3, 1, 1], gap="large")
    with col1:
        if 'file_name' in st.session_state and st.session_state.file_name:
            st.markdown(f"""
            <div class="metric-card">
                <strong>📁 File:</strong> {st.session_state.file_name}
            </div>
            """, unsafe_allow_html=True)
    with col2:
        st.write("")
    with col3:
        if st.button("🔄 Clear & Re-upload", help="Clear data and upload a new file", key="clear_btn"):
            st.session_state.clear()
            st.rerun()
    
    st.markdown("---")

    # Layout with left and right columns for first 4 sections
    left_col, right_col = st.columns([1,1], gap="large")
    with left_col:
        render_donut_section()
        st.write("")
        render_overall_rl_section()
    with right_col:
        render_optimization_summary_section()
        st.write("")
        render_other_tools_section()

    # Full width section
    st.write("")
    render_gradewise_mnm_rl_section()
    
    # Non-Ticketed Activities Summary section (if data exists)
    st.write("")
    render_non_ticketed_summary_section()
    
    st.markdown("---")
    st.info("💡 To update the data, go back to Home page and upload a new Excel file.")

if __name__ == "__main__":
    main()
